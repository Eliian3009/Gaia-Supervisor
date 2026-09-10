"""modules/document_rag.py — Recherche sémantique dans les fichiers locaux.

Utilise Qdrant pour le stockage vectoriel et sentence-transformers pour l'embedding.
Permet de rechercher dans tous les fichiers du PC avec compréhension sémantique.
"""
from __future__ import annotations

import hashlib
import logging
import os
import time
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

# Dossiers à indexer par défaut
DEFAULT_PATHS = [
    "C:/Users/sangoku/Documents",
    "C:/Users/sangoku/Desktop",
    "C:/Users/sangoku/Downloads",
    "C:/Users/sangoku/Gaia-Supervisor",
]

# Extensions de fichiers supportées
SUPPORTED_EXTENSIONS = {
    ".txt", ".md", ".py", ".js", ".ts", ".html", ".css", ".json", ".xml",
    ".csv", ".log", ".ini", ".cfg", ".yaml", ".yml", ".toml", ".rst",
    ".doc", ".docx", ".pdf", ".pptx", ".xlsx",
}


class DocumentRAG:
    """Recherche sémantique dans les fichiers locaux."""
    
    def __init__(self, qdrant_url: str = "http://127.0.0.1:6333"):
        self.qdrant_url = qdrant_url
        self.client = None
        self.encoder = None
        self.collection_name = "documents"
        self._is_indexing = False
    
    def initialize(self) -> bool:
        """Initialise la connexion à Qdrant et le modèle d'embedding."""
        try:
            from qdrant_client import QdrantClient
            from sentence_transformers import SentenceTransformer
            
            self.client = QdrantClient(url=self.qdrant_url)
            self.encoder = SentenceTransformer('all-MiniLM-L6-v2')
            
            # Créer la collection si elle n'existe pas
            self._ensure_collection()
            return True
        except ImportError as e:
            logger.error(f"Dépendance manquante: {e}")
            return False
        except Exception as e:
            logger.error(f"Erreur initialisation: {e}")
            return False
    
    def _ensure_collection(self):
        """Crée la collection Qdrant si elle n'existe pas."""
        try:
            collections = self.client.get_collections().collections
            collection_names = [c.name for c in collections]
            
            if self.collection_name not in collection_names:
                from qdrant_client.models import Distance, VectorParams
                self.client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(
                        size=384,  # Dimension de all-MiniLM-L6-v2
                        distance=Distance.COSINE,
                    ),
                )
                logger.info(f"Collection '{self.collection_name}' créée")
        except Exception as e:
            logger.error(f"Erreur création collection: {e}")
    
    def index_directory(self, path: str, recursive: bool = True) -> int:
        """Indexe tous les fichiers d'un dossier."""
        if not self.client or not self.encoder:
            if not self.initialize():
                return 0
        
        self._is_indexing = True
        indexed = 0
        
        try:
            base_path = Path(path)
            if not base_path.exists():
                logger.warning(f"Chemin inexistant: {path}")
                return 0
            
            # Trouver tous les fichiers
            files = []
            if recursive:
                for ext in SUPPORTED_EXTENSIONS:
                    files.extend(base_path.rglob(f"*{ext}"))
            else:
                for ext in SUPPORTED_EXTENSIONS:
                    files.extend(base_path.glob(f"*{ext}"))
            
            # Indexer chaque fichier
            for file_path in files:
                try:
                    if self._index_file(file_path):
                        indexed += 1
                except Exception as e:
                    logger.error(f"Erreur indexation {file_path}: {e}")
            
            logger.info(f"{indexed} fichiers indexés depuis {path}")
        finally:
            self._is_indexing = False
        
        return indexed
    
    def _index_file(self, file_path: Path) -> bool:
        """Indexe un fichier."""
        try:
            # Lire le contenu
            content = self._read_file(file_path)
            if not content:
                return False
            
            # Vérifier si le fichier a déjà été indexé
            file_hash = hashlib.md5(content.encode()).hexdigest()
            
            # Créer l'embedding
            vector = self.encoder.encode(content[:1000]).limit  # Limiter la taille
            
            # Stocker dans Qdrant
            from qdrant_client.models import PointStruct
            self.client.upsert(
                collection_name=self.collection_name,
                points=[
                    PointStruct(
                        id=hash(str(file_path)),
                        vector=vector.tolist(),
                        payload={
                            "path": str(file_path),
                            "name": file_path.name,
                            "content": content[:500],
                            "hash": file_hash,
                            "indexed_at": time.time(),
                        },
                    ),
                ],
            )
            return True
        except Exception as e:
            logger.error(f"Erreur _index_file: {e}")
            return False
    
    def _read_file(self, file_path: Path) -> Optional[str]:
        """Lit le contenu d'un fichier."""
        try:
            # Fichiers texte
            if file_path.suffix in {".txt", ".md", ".py", ".js", ".ts", ".html", ".css", ".json", ".xml", ".csv", ".log", ".ini", ".cfg", ".yaml", ".yml", ".toml", ".rst"}:
                return file_path.read_text(encoding="utf-8", errors="ignore")
            
            # PDF
            if file_path.suffix == ".pdf":
                try:
                    import fitz  # PyMuPDF
                    doc = fitz.open(file_path)
                    text = ""
                    for page in doc:
                        text += page.get_text()
                    return text
                except ImportError:
                    pass
            
            # DOCX
            if file_path.suffix == ".docx":
                try:
                    from docx import Document
                    doc = Document(file_path)
                    return "\n".join([p.text for p in doc.paragraphs])
                except ImportError:
                    pass
            
            return None
        except Exception as e:
            logger.error(f"Erreur lecture {file_path}: {e}")
            return None
    
    def search(self, query: str, limit: int = 10) -> list[dict]:
        """Recherche sémantique."""
        if not self.client or not self.encoder:
            if not self.initialize():
                return []
        
        try:
            # Créer l'embedding de la requête
            query_vector = self.encoder.encode(query).tolist()
            
            # Rechercher dans Qdrant
            results = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_vector,
                limit=limit,
            )
            
            # Formater les résultats
            formatted = []
            for result in results:
                formatted.append({
                    "score": result.score,
                    "path": result.payload.get("path", ""),
                    "name": result.payload.get("name", ""),
                    "content": result.payload.get("content", "")[:200],
                })
            
            return formatted
        except Exception as e:
            logger.error(f"Erreur recherche: {e}")
            return []
    
    def get_stats(self) -> dict:
        """Statistiques de l'index."""
        if not self.client:
            return {"error": "Non initialisé"}
        
        try:
            info = self.client.get_collection(self.collection_name)
            return {
                "vectors_count": info.vectors_count,
                "indexed_count": info.indexed_vectors_count,
                "status": info.status,
            }
        except Exception as e:
            return {"error": str(e)}
    
    def clear_index(self):
        """Supprime tous les documents indexés."""
        if not self.client:
            return
        
        try:
            self.client.delete_collection(self.collection_name)
            self._ensure_collection()
        except Exception as e:
            logger.error(f"Erreur suppression index: {e}")
    
    @property
    def is_indexing(self) -> bool:
        return self._is_indexing


# Instance globale
document_rag = DocumentRAG()
