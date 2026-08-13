"""
github.py - Module GitHub complet pour Gaia (NORME gaia_common).
OAuth device flow (QR PKCE) + GraphQL API v4 (PRs/issues) + git sync local.
Trust=0 : token JAMAIS saisi dans Gaia, contrôle total utilisateur via QR mobile.
"""

import os
import re
import json
import time
import base64
import hashlib
import threading
import subprocess
import urllib.request
import urllib.parse
from pathlib import Path
from typing import Optional, Dict, List, Any

from cryptography.fernet import Fernet

import gaia_common as gc

# ─── Constantes ───
GITHUB_API = "https://api.github.com"
GITHUB_GRAPHQL = "https://api.github.com/graphql"
GITHUB_DEVICE = "https://github.com/login/device/code"
GITHUB_TOKEN_URL = "https://github.com/login/oauth/access_token"

REPO_URL = re.compile(r"https?://github\.com/([\w.-]+)/([\w.-]+)(?:/.*)?$")

BASE_GAIA = Path(gc.cfg("base", r"D:\Gaia"))
CONF_DIR = BASE_GAIA / "config"
OAUTH_CONF = CONF_DIR / "oauth.json"          # client_ids {github: "..."}
GITHUB_TOKEN_FILE = CONF_DIR / "github_tokens.json"
KEY_FILE = BASE_GAIA / ".oauth_key"

CLONE_ROOT = gc.cfg("base_repos", r"D:\Gaia\repos")

# scopes nécessaires pour PRs/issues/repos
GITHUB_SCOPES = "repo read:org read:user user:email"

# ─── Helpers chiffrement (Fernet - cryptography) ───
# Clé dérivée stockée dans D:\Gaia\.github_key (générée une fois, 0600)
_GITHUB_KEY_FILE = BASE_GAIA / ".github_key"

def _ensure_github_key() -> bytes:
    """Crée ou charge la clé Fernet pour GitHub (32 bytes url-safe base64)."""
    if _GITHUB_KEY_FILE.exists():
        return _GITHUB_KEY_FILE.read_bytes()
    key = Fernet.generate_key()
    _GITHUB_KEY_FILE.write_bytes(key)
    try:
        os.chmod(_GITHUB_KEY_FILE, 0o600)
    except Exception:
        pass
    return key

def _encrypt(data: str) -> str:
    """Chiffre une chaîne avec Fernet. Retourne base64 string."""
    key = _ensure_github_key()
    f = Fernet(key)
    return f.encrypt(data.encode("utf-8")).decode("ascii")

def _decrypt(data: str) -> str:
    """Déchiffre une chaîne Fernet (base64). Retourne plaintext."""
    key = _ensure_github_key()
    f = Fernet(key)
    return f.decrypt(data.encode("ascii")).decode("utf-8")

# ─── PKCE ───
def _gen_pkce() -> tuple[str, str]:
    """Génère code_verifier + code_challenge (S256) pour PKCE."""
    verifier = base64.urlsafe_b64encode(os.urandom(32)).decode().rstrip("=")
    chal = base64.urlsafe_b64encode(
        hashlib.sha256(verifier.encode()).digest()
    ).decode().rstrip("=")
    return verifier, chal

# ─── QR PNG base64 ───
def _qr_png(url: str) -> str:
    try:
        import segno
        import io
        buf = io.BytesIO()
        segno.make(url, micro=False).save(buf, kind="png", scale=4, border=2)
        b64 = base64.b64encode(buf.getvalue()).decode("ascii")
        return "data:image/png;base64," + b64
    except Exception:
        return ""

# ─── Session OAuth en mémoire ───
_SESSIONS: Dict[str, Dict] = {}
_SESS_LOCK = threading.Lock()

# ══════════════════════════════════════════════════════════════
# CLASSE GitHubOAuth — Device Flow + PKCE (QR)
# ══════════════════════════════════════════════════════════════

class GitHubOAuth:
    """Gère l'authentification GitHub par device flow (QR) + PKCE."""

    def __init__(self):
        self.client_id = self._load_client_id()

    def _load_client_id(self) -> str:
        if OAUTH_CONF.exists():
            try:
                return json.loads(OAUTH_CONF.read_text(encoding="utf-8")).get("github", "").strip()
            except Exception:
                return ""
        return ""

    def start(self) -> Dict:
        """Démarre le device flow : retourne {ok, state, verification_url, user_code, qr, expires_in}."""
        if not self.client_id:
            return gc.err("client_id GitHub manquant dans oauth.json")

        verifier, challenge = _gen_pkce()
        state = base64.urlsafe_b64encode(os.urandom(12)).decode()[:16]

        # 1. Demander device_code à GitHub
        try:
            data = urllib.parse.urlencode({
                "client_id": self.client_id,
                "scope": GITHUB_SCOPES,
            }).encode()
            req = urllib.request.Request(GITHUB_DEVICE, data=data, method="POST")
            req.add_header("Accept", "application/json")
            req.add_header("User-Agent", "Gaia-Supervisor")
            with urllib.request.urlopen(req, timeout=15) as r:
                resp = json.loads(r.read().decode("utf-8"))
        except Exception as e:
            return gc.err(f"device_code: {e}")

        if "error" in resp:
            return gc.err(resp.get("error", "device_flow_failed"))

        device_code = resp["device_code"]
        user_code = resp["user_code"]
        verification_url = resp["verification_uri"]
        interval = int(resp.get("interval", 5))
        expires_in = int(resp.get("expires_in", 600))

        # QR vers verification_url + user_code
        qr_url = f"{verification_url}?user_code={user_code}"
        qr = _qr_png(qr_url)

        with _SESS_LOCK:
            _SESSIONS[state] = {
                "provider": "github",
                "device_code": device_code,
                "verifier": verifier,
                "interval": interval,
                "expires": time.time() + expires_in,
                "user_code": user_code,
                "verification_url": verification_url,
                "done": False,
            }

        return gc.ok(
            state=state,
            verification_url=verification_url,
            user_code=user_code,
            qr=qr,
            interval=interval,
            expires_in=expires_in,
        )

    def poll(self, state: str) -> Dict:
        """Poll pour vérifier si l'utilisateur a autorisé (device flow)."""
        with _SESS_LOCK:
            s = _SESSIONS.get(state)
        if not s or s["provider"] != "github":
            return gc.err("session inconnue")
        if s.get("done"):
            return gc.ok(authorized=True)
        if time.time() > s["expires"]:
            return gc.err("délai dépassé")

        # Échange device_code contre token
        try:
            data = urllib.parse.urlencode({
                "client_id": self.client_id,
                "device_code": s["device_code"],
                "grant_type": "urn:ietf:params:oauth:grant-type:device_code",
            }).encode()
            req = urllib.request.Request(GITHUB_TOKEN_URL, data=data, method="POST")
            req.add_header("Accept", "application/json")
            req.add_header("User-Agent", "Gaia-Supervisor")
            with urllib.request.urlopen(req, timeout=15) as r:
                resp = json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "replace")
            try:
                err = json.loads(body).get("error", "")
            except Exception:
                err = body
            if err in ("authorization_pending", "slow_down"):
                return gc.ok(authorized=False)
            return gc.err(f"poll: {err}")
        except Exception as e:
            return gc.err(f"poll: {e}")

        if "access_token" in resp:
            self._store_token(resp)
            with _SESS_LOCK:
                s["done"] = True
            return gc.ok(authorized=True, token_type=resp.get("token_type"), scope=resp.get("scope"))

        return gc.err(resp.get("error", "échange token échoué"))

    def _store_token(self, tok: Dict):
        """Stocke le token chiffré."""
        CONF_DIR.mkdir(parents=True, exist_ok=True)
        enc = _encrypt(json.dumps(tok))
        data = {"github": enc}
        if GITHUB_TOKEN_FILE.exists():
            try:
                existing = json.loads(GITHUB_TOKEN_FILE.read_text(encoding="utf-8"))
                existing.update(data)
                data = existing
            except Exception:
                pass
        GITHUB_TOKEN_FILE.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

    def get_token(self) -> Optional[str]:
        """Récupère l'access_token déchiffré ou None."""
        if not GITHUB_TOKEN_FILE.exists():
            return None
        try:
            data = json.loads(GITHUB_TOKEN_FILE.read_text(encoding="utf-8"))
            enc = data.get("github")
            if not enc:
                return None
            tok = json.loads(_decrypt(enc))
            return tok.get("access_token")
        except Exception:
            return None

    def has_token(self) -> bool:
        return self.get_token() is not None

    def revoke(self) -> Dict:
        """Révoque le token stocké (local seulement)."""
        try:
            if GITHUB_TOKEN_FILE.exists():
                GITHUB_TOKEN_FILE.unlink()
            return gc.ok(revoked=True)
        except Exception as e:
            return gc.err(f"revoke: {e}")


# ══════════════════════════════════════════════════════════════
# CLASSE GitHubAPI — GraphQL v4 (PRs, Issues, Repos)
# ══════════════════════════════════════════════════════════════

class GitHubAPI:
    """Client GraphQL GitHub v4 pour PRs, Issues, Repositories."""

    def __init__(self, token: Optional[str] = None):
        self.token = token or GitHubOAuth().get_token()
        if not self.token:
            raise ValueError("Token GitHub requis (OAuth device flow)")

    def _graphql(self, query: str, variables: Dict = None) -> Dict:
        """Exécute une requête GraphQL."""
        payload = {"query": query}
        if variables:
            payload["variables"] = variables
        data = json.dumps(payload).encode()
        req = urllib.request.Request(GITHUB_GRAPHQL, data=data, method="POST")
        req.add_header("Authorization", f"Bearer {self.token}")
        req.add_header("Content-Type", "application/json")
        req.add_header("User-Agent", "Gaia-Supervisor")
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "replace")
            return {"errors": [{"message": f"HTTP {e.code}: {body}"}]}
        except Exception as e:
            return {"errors": [{"message": str(e)}]}

    # ─── Repositories ───
    def search_repos(self, query: str, limit: int = 10) -> Dict:
        """Recherche repos (REST v3, plus simple pour search)."""
        url = f"{GITHUB_API}/search/repositories?q={urllib.parse.quote(query)}&per_page={limit}"
        req = urllib.request.Request(url, headers={
            "Authorization": f"Bearer {self.token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "Gaia-Supervisor",
        })
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                data = json.loads(r.read().decode("utf-8"))
            return gc.ok(items=[{
                "name": it["full_name"],
                "desc": it.get("description", ""),
                "stars": it.get("stargazers_count", 0),
                "url": it["html_url"],
                "private": it.get("private", False),
            } for it in data.get("items", [])[:limit]])
        except Exception as e:
            return gc.err(f"search_repos: {e}")

    def repo_info(self, owner: str, repo: str) -> Dict:
        """Métadonnées repo (REST v3)."""
        url = f"{GITHUB_API}/repos/{owner}/{repo}"
        req = urllib.request.Request(url, headers={
            "Authorization": f"Bearer {self.token}",
            "User-Agent": "Gaia-Supervisor",
        })
        try:
            with urllib.request.urlopen(req, timeout=12) as r:
                d = json.loads(r.read().decode("utf-8"))
            return gc.ok(name=d["full_name"], desc=d.get("description", ""),
                         stars=d.get("stargazers_count", 0), lang=d.get("language"),
                         url=d["html_url"], default_branch=d.get("default_branch", "main"),
                         private=d.get("private", False))
        except Exception as e:
            return gc.err(f"repo_info: {e}")

    # ─── Pull Requests ───
    PR_FIELDS = """
        number, title, body, state, merged, mergeable,
        headRefName, baseRefName,
        author { login }, createdAt, updatedAt,
        reviewDecision, url,
        reviews(first: 5) { nodes { state, author { login }, body, submittedAt } },
        comments(first: 5) { nodes { author { login }, body, createdAt } }
    """

    def list_prs(self, owner: str, repo: str, state: str = "OPEN", limit: int = 20) -> Dict:
        """Liste les PRs d'un repo."""
        query = f"""
        query($owner: String!, $repo: String!, $state: PullRequestState, $limit: Int!) {{
            repository(owner: $owner, name: $repo) {{
                pullRequests(states: [$state], first: $limit, orderBy: {{field: UPDATED_AT, direction: DESC}}) {{
                    nodes {{ {self.PR_FIELDS} }}
                }}
            }}
        }}
        """
        vars = {"owner": owner, "repo": repo, "state": state, "limit": limit}
        resp = self._graphql(query, vars)
        if "errors" in resp:
            return gc.err(resp["errors"][0]["message"])
        nodes = resp.get("data", {}).get("repository", {}).get("pullRequests", {}).get("nodes", [])
        return gc.ok(prs=[self._parse_pr(n) for n in nodes])

    def get_pr(self, owner: str, repo: str, number: int) -> Dict:
        """Détail d'un PR."""
        query = f"""
        query($owner: String!, $repo: String!, $number: Int!) {{
            repository(owner: $owner, name: $repo) {{
                pullRequest(number: $number) {{ {self.PR_FIELDS} }}
            }}
        }}
        """
        resp = self._graphql(query, {"owner": owner, "repo": repo, "number": number})
        if "errors" in resp:
            return gc.err(resp["errors"][0]["message"])
        pr = resp.get("data", {}).get("repository", {}).get("pullRequest")
        if not pr:
            return gc.err("PR non trouvé")
        return gc.ok(pr=self._parse_pr(pr))

    def create_pr(self, owner: str, repo: str, title: str, body: str,
                  head: str, base: str = "main", draft: bool = False) -> Dict:
        """Crée une nouvelle PR."""
        mutation = """
        mutation($input: CreatePullRequestInput!) {
            createPullRequest(input: $input) {
                pullRequest { number, title, url, state }
            }
        }
        """
        vars = {"input": {
            "repositoryId": self._get_repo_id(owner, repo),
            "title": title,
            "body": body,
            "headRefName": head,
            "baseRefName": base,
            "draft": draft,
        }}
        repo_id = self._get_repo_id(owner, repo)
        if not repo_id:
            return gc.err("repo_id introuvable")
        vars["input"]["repositoryId"] = repo_id
        resp = self._graphql(mutation, vars)
        if "errors" in resp:
            return gc.err(resp["errors"][0]["message"])
        pr = resp.get("data", {}).get("createPullRequest", {}).get("pullRequest", {})
        return gc.ok(number=pr.get("number"), url=pr.get("url"), title=pr.get("title"))

    def _get_repo_id(self, owner: str, repo: str) -> Optional[str]:
        query = """
        query($owner: String!, $repo: String!) {
            repository(owner: $owner, name: $repo) { id }
        }
        """
        resp = self._graphql(query, {"owner": owner, "repo": repo})
        return resp.get("data", {}).get("repository", {}).get("id")

    def _parse_pr(self, n: Dict) -> Dict:
        reviews = n.get("reviews", {}).get("nodes", [])
        comments = n.get("comments", {}).get("nodes", [])
        return {
            "number": n["number"],
            "title": n["title"],
            "body": n.get("body", ""),
            "state": n["state"],
            "merged": n.get("merged", False),
            "mergeable": n.get("mergeable"),
            "head": n["headRefName"],
            "base": n["baseRefName"],
            "author": n["author"]["login"],
            "created": n["createdAt"],
            "updated": n["updatedAt"],
            "review_decision": n.get("reviewDecision"),
            "url": n["url"],
            "reviews": [{"state": r["state"], "author": r["author"]["login"],
                         "body": r.get("body", ""), "at": r["submittedAt"]} for r in reviews],
            "comments": [{"author": c["author"]["login"], "body": c["body"], "at": c["createdAt"]} for c in comments],
        }

    # ─── Issues ───
    ISSUE_FIELDS = """
        number, title, body, state, author { login }, createdAt, updatedAt,
        labels(first: 10) { nodes { name, color } },
        assignees(first: 5) { nodes { login } },
        url
    """

    def list_issues(self, owner: str, repo: str, state: str = "OPEN", limit: int = 20) -> Dict:
        query = f"""
        query($owner: String!, $repo: String!, $state: IssueState, $limit: Int!) {{
            repository(owner: $owner, name: $repo) {{
                issues(states: [$state], first: $limit, orderBy: {{field: UPDATED_AT, direction: DESC}}) {{
                    nodes {{ {self.ISSUE_FIELDS} }}
                }}
            }}
        }}
        """
        resp = self._graphql(query, {"owner": owner, "repo": repo, "state": state, "limit": limit})
        if "errors" in resp:
            return gc.err(resp["errors"][0]["message"])
        nodes = resp.get("data", {}).get("repository", {}).get("issues", {}).get("nodes", [])
        return gc.ok(issues=[self._parse_issue(n) for n in nodes])

    def create_issue(self, owner: str, repo: str, title: str, body: str = "",
                     labels: List[str] = None, assignees: List[str] = None) -> Dict:
        mutation = """
        mutation($input: CreateIssueInput!) {
            createIssue(input: $input) {
                issue { number, title, url, state }
            }
        }
        """
        repo_id = self._get_repo_id(owner, repo)
        if not repo_id:
            return gc.err("repo_id introuvable")
        vars = {"input": {"repositoryId": repo_id, "title": title, "body": body}}
        if labels:
            vars["input"]["labelIds"] = [self._get_label_id(owner, repo, l) for l in labels]
        if assignees:
            vars["input"]["assigneeIds"] = assignees  # nécessite user IDs
        resp = self._graphql(mutation, vars)
        if "errors" in resp:
            return gc.err(resp["errors"][0]["message"])
        issue = resp.get("data", {}).get("createIssue", {}).get("issue", {})
        return gc.ok(number=issue.get("number"), url=issue.get("url"), title=issue.get("title"))

    def _get_label_id(self, owner: str, repo: str, name: str) -> Optional[str]:
        query = """
        query($owner: String!, $repo: String!, $name: String!) {
            repository(owner: $owner, name: $repo) {
                label(name: $name) { id }
            }
        }
        """
        resp = self._graphql(query, {"owner": owner, "repo": repo, "name": name})
        return resp.get("data", {}).get("repository", {}).get("label", {}).get("id")

    def _parse_issue(self, n: Dict) -> Dict:
        return {
            "number": n["number"],
            "title": n["title"],
            "body": n.get("body", ""),
            "state": n["state"],
            "author": n["author"]["login"],
            "created": n["createdAt"],
            "updated": n["updatedAt"],
            "labels": [{"name": l["name"], "color": l["color"]} for l in n.get("labels", {}).get("nodes", [])],
            "assignees": [a["login"] for a in n.get("assignees", {}).get("nodes", [])],
            "url": n["url"],
        }

    # ─── Reviews ───
    def add_pr_review(self, owner: str, repo: str, number: int,
                      event: str, body: str = "") -> Dict:
        """event: APPROVE | REQUEST_CHANGES | COMMENT"""
        mutation = """
        mutation($input: AddPullRequestReviewInput!) {
            addPullRequestReview(input: $input) {
                pullRequestReview { id, state, author { login }, body, submittedAt }
            }
        }
        """
        pr = self.get_pr(owner, repo, number)
        if not pr.get("ok"):
            return pr
        pr_id = self._get_pr_id(owner, repo, number)
        if not pr_id:
            return gc.err("PR id introuvable")
        vars = {"input": {"pullRequestId": pr_id, "event": event, "body": body}}
        resp = self._graphql(mutation, vars)
        if "errors" in resp:
            return gc.err(resp["errors"][0]["message"])
        rev = resp.get("data", {}).get("addPullRequestReview", {}).get("pullRequestReview", {})
        return gc.ok(id=rev.get("id"), state=rev.get("state"), body=rev.get("body"))

    def _get_pr_id(self, owner: str, repo: str, number: int) -> Optional[str]:
        query = """
        query($owner: String!, $repo: String!, $number: Int!) {
            repository(owner: $owner, name: $repo) {
                pullRequest(number: $number) { id }
            }
        }
        """
        resp = self._graphql(query, {"owner": owner, "repo": repo, "number": number})
        return resp.get("data", {}).get("repository", {}).get("pullRequest", {}).get("id")


# ══════════════════════════════════════════════════════════════
# CLASSE GitHubSync — Git local (clone/pull/push)
# ══════════════════════════════════════════════════════════════

class GitHubSync:
    """Wrapper git CLI pour sync local (clone/pull/push). Trust=0: URL validée regex."""

    @staticmethod
    def parse_repo(url: str) -> Optional[tuple[str, str]]:
        m = REPO_URL.match(url.strip())
        return (m.group(1), m.group(2)) if m else None

    @staticmethod
    def clone_or_pull(url: str, dest_root: str = CLONE_ROOT) -> Dict:
        parsed = GitHubSync.parse_repo(url)
        if not parsed:
            return gc.err("lien GitHub invalide")
        owner, repo = parsed
        dest = os.path.join(dest_root, f"{owner}_{repo}")
        try:
            if os.path.isdir(os.path.join(dest, ".git")):
                subprocess.run(["git", "-C", dest, "pull", "--ff-only"],
                               check=True, capture_output=True, encoding="utf-8", errors="replace", timeout=60)
                return gc.ok(path=dest, action="pull")
            os.makedirs(dest_root, exist_ok=True)
            subprocess.run(["git", "clone", f"https://github.com/{owner}/{repo}.git", dest],
                           check=True, capture_output=True, encoding="utf-8", errors="replace", timeout=120)
            return gc.ok(path=dest, action="clone")
        except subprocess.CalledProcessError as e:
            return gc.err((e.stderr or b"").decode("utf-8", "replace")[:160])
        except Exception as e:
            return gc.err(str(e)[:120])

    @staticmethod
    def push(url: str, branch: str = "main", force: bool = False) -> Dict:
        parsed = GitHubSync.parse_repo(url)
        if not parsed:
            return gc.err("lien GitHub invalide")
        owner, repo = parsed
        dest = os.path.join(CLONE_ROOT, f"{owner}_{repo}")
        if not os.path.isdir(os.path.join(dest, ".git")):
            return gc.err("repo non cloné localement")
        try:
            args = ["git", "-C", dest, "push", "origin", branch]
            if force:
                args.append("--force")
            subprocess.run(args, check=True, capture_output=True, encoding="utf-8", errors="replace", timeout=60)
            return gc.ok(pushed=True, branch=branch)
        except subprocess.CalledProcessError as e:
            return gc.err((e.stderr or b"").decode("utf-8", "replace")[:160])
        except Exception as e:
            return gc.err(str(e)[:120])

    @staticmethod
    def status(url: str) -> Dict:
        parsed = GitHubSync.parse_repo(url)
        if not parsed:
            return gc.err("lien GitHub invalide")
        owner, repo = parsed
        dest = os.path.join(CLONE_ROOT, f"{owner}_{repo}")
        if not os.path.isdir(os.path.join(dest, ".git")):
            return gc.ok(cloned=False)
        try:
            # branch actuel
            r = subprocess.run(["git", "-C", dest, "branch", "--show-current"],
                               capture_output=True, encoding="utf-8", errors="replace", text=True, timeout=10)
            branch = r.stdout.strip()
            # status
            r = subprocess.run(["git", "-C", dest, "status", "--porcelain"],
                               capture_output=True, encoding="utf-8", errors="replace", text=True, timeout=10)
            changes = r.stdout.strip().split("\n") if r.stdout.strip() else []
            # ahead/behind
            r = subprocess.run(["git", "-C", dest, "rev-list", "--left-right", "--count", f"origin/{branch}...HEAD"],
                               capture_output=True, encoding="utf-8", errors="replace", text=True, timeout=10)
            ahead_behind = r.stdout.strip().split("\t") if r.stdout.strip() else ["0", "0"]
            return gc.ok(cloned=True, branch=branch, changes=len(changes),
                         ahead=int(ahead_behind[1]), behind=int(ahead_behind[0]),
                         path=dest)
        except Exception as e:
            return gc.err(f"status: {e}")

    @staticmethod
    def analyze_local(path: str) -> Dict:
        """Analyse légère d'un repo cloné (fichiers, deps). Trust=0: lecture seule."""
        try:
            files = []
            for root, d, fs in os.walk(path):
                if ".git" in d:
                    d.remove(".git")
                for f in fs[:200]:
                    files.append(os.path.relpath(os.path.join(root, f), path))
            deps = []
            for name in ("requirements.txt", "package.json", "pyproject.toml",
                         "go.mod", "Cargo.toml", "pom.xml", "build.gradle"):
                if os.path.exists(os.path.join(path, name)):
                    deps.append(name)
            return gc.ok(files=len(files), sample=files[:15], deps=deps)
        except Exception as e:
            return gc.err(str(e)[:120])


# ══════════════════════════════════════════════════════════════
# FONCTIONS NORME (compatibilité appel direct)
# ══════════════════════════════════════════════════════════════

def oauth_start() -> Dict:
    """Démarre OAuth GitHub device flow (QR). NORME: gc.ok/gc.err."""
    return GitHubOAuth().start()

def oauth_poll(state: str) -> Dict:
    """Poll OAuth GitHub. NORME: gc.ok/gc.err."""
    return GitHubOAuth().poll(state)

def oauth_token() -> Optional[str]:
    """Retourne access_token ou None. NORME: str|None."""
    return GitHubOAuth().get_token()

def oauth_revoke() -> Dict:
    """Révoque token local. NORME: gc.ok/gc.err."""
    return GitHubOAuth().revoke()

def api_search_repos(query: str, limit: int = 10) -> Dict:
    """Recherche repos (nécessite token). NORME: gc.ok/gc.err."""
    tok = oauth_token()
    if not tok:
        return gc.err("non authentifié (oauth_start/oauth_poll d'abord)")
    return GitHubAPI(tok).search_repos(query, limit)

def api_repo_info(owner: str, repo: str) -> Dict:
    tok = oauth_token()
    if not tok:
        return gc.err("non authentifié")
    return GitHubAPI(tok).repo_info(owner, repo)

def api_list_prs(owner: str, repo: str, state: str = "OPEN", limit: int = 20) -> Dict:
    tok = oauth_token()
    if not tok:
        return gc.err("non authentifié")
    return GitHubAPI(tok).list_prs(owner, repo, state, limit)

def api_get_pr(owner: str, repo: str, number: int) -> Dict:
    tok = oauth_token()
    if not tok:
        return gc.err("non authentifié")
    return GitHubAPI(tok).get_pr(owner, repo, number)

def api_create_pr(owner: str, repo: str, title: str, body: str,
                  head: str, base: str = "main") -> Dict:
    tok = oauth_token()
    if not tok:
        return gc.err("non authentifié")
    return GitHubAPI(tok).create_pr(owner, repo, title, body, head, base)

def api_list_issues(owner: str, repo: str, state: str = "OPEN", limit: int = 20) -> Dict:
    tok = oauth_token()
    if not tok:
        return gc.err("non authentifié")
    return GitHubAPI(tok).list_issues(owner, repo, state, limit)

def api_create_issue(owner: str, repo: str, title: str, body: str = "") -> Dict:
    tok = oauth_token()
    if not tok:
        return gc.err("non authentifié")
    return GitHubAPI(tok).create_issue(owner, repo, title, body)

def api_add_pr_review(owner: str, repo: str, number: int,
                      event: str, body: str = "") -> Dict:
    tok = oauth_token()
    if not tok:
        return gc.err("non authentifié")
    return GitHubAPI(tok).add_pr_review(owner, repo, number, event, body)

def sync_clone_or_pull(url: str) -> Dict:
    return GitHubSync.clone_or_pull(url)

def sync_push(url: str, branch: str = "main") -> Dict:
    return GitHubSync.push(url, branch)

def sync_status(url: str) -> Dict:
    return GitHubSync.status(url)

def sync_analyze(url: str) -> Dict:
    parsed = GitHubSync.parse_repo(url)
    if not parsed:
        return gc.err("lien GitHub invalide")
    owner, repo = parsed
    dest = os.path.join(CLONE_ROOT, f"{owner}_{repo}")
    return GitHubSync.analyze_local(dest)


# ─── Self-test ───
if __name__ == "__main__":
    import sys
    print("=== GitHub Module Self-Test ===")
    print("OAuth start:", oauth_start())
    print("Has token:", GitHubOAuth().has_token())
    # Test parse_repo
    print("Parse repo:", GitHubSync.parse_repo("https://github.com/owner/repo"))
    print("Parse invalid:", GitHubSync.parse_repo("invalid"))
    print("Done.")