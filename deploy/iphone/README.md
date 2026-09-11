# 📱 iPhone — Gaia App (**CHAT SEULEMENT**)

> **Contrainte produit :** l’iPhone est un client **chat seulement** — **pas les 34 apps**, pas Pentest Hub / RAG UI / suite bureau.  
> **Non validé** dans l’audit cloud. IP `10.0.0.11` = `deploy/` uniquement (`gaia.mobile.json` **sans IP**, `"surface": "chat"`).  
> Ports / rôles : [RESEAU-ET-COMM.md](../../docs/RESEAU-ET-COMM.md). L’iPhone est **iOS**, pas Omarchy. WhatsApp (autre canal chat) n’est **pas** ce dossier.

**Device** : iPhone (iOS 26)  
**IP** : 10.0.0.11 (WiFi dynamique — **deploy**, pas JSON installateur)  
**Rôle** : Chat seulement avec l'IA locale Gaia (pas la suite d'apps)  
**OS** : iOS 26

---

## 📋 Spécifications

| Ressource | Valeur |
|-----------|--------|
| **Modèle** | iPhone (iOS 26+) |
| **Réseau** | WiFi + 5G/4G |
| **Rôle** | App mobile **chat seulement** (pas les 34 apps) |
| **Langage** | Swift 6 + SwiftUI |

---

## 🛠️ Software requis

| Logiciel | Version | Usage |
|----------|---------|-------|
| **Xcode** | 16+ | Développement iOS |
| **Swift** | 6.0 | Langage principal |
| **SwiftUI** | 6.0 | Interface utilisateur |
| **Alamofire** | 5.9+ | Requêtes HTTP |

---

## 🚀 Installation (Mac + Xcode)

### 1. Cloner le projet

```bash
git clone https://github.com/Eliian3009/Gaia-Supervisor.git
cd Gaia-Supervisor/deploy/iphone
```

### 2. Ouvrir dans Xcode

```bash
open GaiaApp.xcodeproj
```

### 3. Configurer les URLs

```swift
// GaiaApp/Config.swift
import Foundation

enum GaiaConfig {
    // URL du RAG Server (mini-PC)
    static let ragServerURL = "http://10.0.0.2:8000"
    
    // URL d'Ollama (PC-Puissance)
    static let ollamaURL = "http://10.0.0.1:11434"
    
    // URL de Qdrant (mini-PC)
    static let qdrantURL = "http://10.0.0.2:6333"
    
    // Modèle principal
    static let defaultModel = "hf.co/JonathanColetti/Qwen3.8-27B-Uncensored-GGUF:Q4_K_M"
}
```

### 4. Build & Run

```bash
# Sur simulateur
xcodebuild -scheme GaiaApp -destination 'platform=iOS Simulator,name=iPhone 16 Pro' build

# Sur device
xcodebuild -scheme GaiaApp -destination 'platform=iOS,name=iPhone' build
```

---

## 📱 Fonctionnalités de l'app

| Écran | Fonctionnalités |
|-------|-----------------|
| **Chat** | Dialoguer avec Gaia (Qwen3.8-27B) |
| **Recherche** | Recherche sémantique (RAG) |
| **Apprentissage** | Cours, tutoriels, quiz |
| **Calendrier** | Synchronisé avec Gaia-OS |
| **Météo** | Prévisions locales |
| **Réglages** | URLs serveurs, modèle, etc. |

---

## 🔌 API Endpoints

| Endpoint | Usage |
|----------|-------|
| `GET /api/tags` | Liste des modèles disponibles |
| `POST /api/generate` | Génération de texte |
| `POST /api/chat` | Chat conversationnel |
| `POST /rag/search` | Recherche RAG |
| `GET /health` | État du serveur |

---

## 🔥 Sécurité

```swift
// GaiaApp/Security.swift
import Foundation

class GaiaSecurity {
    // TLS/HTTPS (à activer en production)
    static let useTLS = false
    
    // Certificate pinning (optionnel)
    static let pinnedCertificates: [Data] = []
    
    // Authentification (optionnel)
    static let apiKey = "YOUR_SECURE_API_KEY"
}
```

---

## 📁 Structure du projet

```
deploy/iphone/
├── GaiaApp/
│   ├── GaiaApp.swift              # App entry point
│   ├── ContentView.swift          # Main view
│   ├── Views/
│   │   ├── ChatView.swift         # Chat IA
│   │   ├── SearchView.swift       # Recherche RAG
│   │   ├── LearningView.swift     # Apprentissage
│   │   ├── CalendarView.swift     # Calendrier
│   │   ├── WeatherView.swift      # Météo
│   │   └── SettingsView.swift     # Réglages
│   ├── Models/
│   │   ├── ChatMessage.swift
│   │   ├── SearchResult.swift
│   │   └── WeatherData.swift
│   ├── Services/
│   │   ├── APIService.swift       # Requêtes HTTP
│   │   ├── ChatService.swift      # Chat Ollama
│   │   ├── RAGService.swift       # Recherche Qdrant
│   │   └── WeatherService.swift   # Météo
│   ├── Utils/
│   │   ├── Config.swift           # Configuration
│   │   └── Security.swift         # Sécurité
│   └── Assets.xcassets/           # Images, icônes
├── GaiaApp.xcodeproj/
└── README.md
```

---

## 📊 Écrans de l'app

### 1. Chat IA
- Interface de chat temps réel
- Historique des conversations
- Streaming des réponses
- Mode voix (dictée + TTS)

### 2. Recherche
- Recherche sémantique dans Qdrant
- Résultats avec score de pertinence
- Filtrage par source
- Historique des recherches

### 3. Apprentissage
- Cours et tutoriels
- Quiz interactifs
- Suivi de progrès
- Synchronisation avec Gaia-OS

### 4. Calendrier
- Vue jour/semaine/mois
- Événements Gaia-OS
- Rappels
- Synchronisation temps réel

### 5. Météo
- Prévisions locales
- Alertes météo
- Historique
- Multi-villes

---

## 🔧 Maintenance

```bash
# Mise à jour
git pull origin main

# Dans Xcode
# Product → Clean Build Folder
# Product → Build

# Déploiement TestFlight
# Xcode → Product → Archive → Distribute App
```

---

## 📊 Commandes API (depuis l'app)

```swift
// Chat avec Ollama
POST http://10.0.0.1:11434/api/chat
{
  "model": "hf.co/JonathanColetti/Qwen3.8-27B-Uncensored-GGUF:Q4_K_M",
  "messages": [{"role": "user", "content": "Bonjour"}],
  "stream": true
}

// Recherche RAG
POST http://10.0.0.2:8000/rag/search
{
  "query": "Qu'est-ce que TRUST=0 ?",
  "top_k": 5
}
```

---

*Préconfiguration générée le 2026-09-06 — Robartalito*
