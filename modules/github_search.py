r"""github_search.py - Moteur de recherche GitHub + analyse de repo/lien.
Recherche publique (API GitHub, sans token pour la recherche basique).
Injection d'un lien repo -> clone local (F:\gaia\repos ou gc.cfg("base", r"D:\Gaia")) ou
analyse metadonnees. OFFLINE-FIRST: si pas de reseau, echec propre.
Trust=0: le lien est valide par regex, jamais exec sur contenu externe.
NORME: api_get/post non utilises (appel direct urllib vers api.github.com).
"""
import re
import os
import json
import gaia_common as gc  # NORME: source unique de config
import urllib.request
import urllib.error
import urllib.parse
import subprocess
import tempfile

REPO_URL = re.compile(r"https?://github\.com/([\w.-]+)/([\w.-]+)(?:/.*)?$")
GITHUB_API = "https://api.github.com"

# dossier de clone local (sur la cle USB ou disque Gaia) -> via gaia_common
CLONE_ROOT = gc.cfg("base_repos", r"D:\Gaia\repos")


def search_repos(query, limit=10):
    """Recherche publique de repos GitHub. Retourne liste de dicts ou
    {'error': ...} si reseau absent / rate limit."""
    url = f"{GITHUB_API}/search/repositories?q={urllib.parse.quote(query)}&per_page={limit}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Gaia-Supervisor",
                                                    "Accept": "application/vnd.github+json"})
        with urllib.request.urlopen(req, timeout=12) as r:
            data = json.loads(r.read().decode("utf-8", "replace"))
        return [{"name": it["full_name"], "desc": it.get("description", ""),
                 "stars": it.get("stargazers_count", 0), "url": it["html_url"]}
                for it in data.get("items", [])[:limit]]
    except urllib.error.URLError as e:
        return {"error": f"réseau : {e}"}
    except Exception as e:
        return {"error": str(e)[:120]}


def parse_repo(url):
    """Valide un lien GitHub et retourne (owner, repo) ou None."""
    m = REPO_URL.match(url.strip())
    return (m.group(1), m.group(2)) if m else None


def repo_info(owner, repo):
    """Metadonnees d'un repo (sans clone)."""
    url = f"{GITHUB_API}/repos/{owner}/{repo}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Gaia-Supervisor"})
        with urllib.request.urlopen(req, timeout=12) as r:
            d = json.loads(r.read().decode("utf-8", "replace"))
        return {"name": d["full_name"], "desc": d.get("description", ""),
                "stars": d.get("stargazers_count", 0),
                "lang": d.get("language"), "url": d["html_url"],
                "default_branch": d.get("default_branch", "main")}
    except Exception as e:
        return {"error": str(e)[:120]}


def clone_or_pull(url, dest_root=CLONE_ROOT):
    """Clone (ou pull) un repo localement. Trust=0: url validee par regex
    avant, jamais de commande injectee. Retourne chemin local ou erreur."""
    parsed = parse_repo(url)
    if not parsed:
        return {"error": "lien GitHub invalide"}
    owner, repo = parsed
    dest = os.path.join(dest_root, f"{owner}_{repo}")
    try:
        if os.path.isdir(os.path.join(dest, ".git")):
            subprocess.run(["git", "-C", dest, "pull", "--ff-only"],
                           check=True, capture_output=True, encoding="utf-8", errors="replace", timeout=60)
            return {"path": dest, "action": "pull"}
        os.makedirs(dest_root, exist_ok=True)
        subprocess.run(["git", "clone", f"https://github.com/{owner}/{repo}.git", dest],
                       check=True, capture_output=True, encoding="utf-8", errors="replace", timeout=120)
        return {"path": dest, "action": "clone"}
    except subprocess.CalledProcessError as e:
        return {"error": (e.stderr or b"").decode("utf-8", "replace")[:160]}
    except Exception as e:
        return {"error": str(e)[:120]}


def analyze_local(path):
    """Analyse legere d'un repo clonne: liste fichiers, deps detectees,
    taille. Trust=0: lecture seule, jamais exec."""
    try:
        files = []
        for root, d, fs in os.walk(path):
            if ".git" in d:
                d.remove(".git")
            for f in fs[:200]:
                files.append(os.path.relpath(os.path.join(root, f), path))
        # deps
        deps = []
        for name in ("requirements.txt", "package.json", "pyproject.toml",
                     "go.mod", "Cargo.toml"):
            if os.path.exists(os.path.join(path, name)):
                deps.append(name)
        return {"files": len(files), "sample": files[:15], "deps": deps}
    except Exception as e:
        return {"error": str(e)[:120]}
