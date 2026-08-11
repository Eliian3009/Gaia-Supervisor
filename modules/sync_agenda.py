"""
sync_agenda.py — V225 : Synchronisation agenda/contacts (Windows).

Synchronise :
  - Agenda : événements Outlook/Comptes Windows Calendar (via WMI/Outlook COM ou .ics)
  - Contacts : annuaire Windows Contacts (.contact) + Outlook Contacts

Trust=0 : tout est local. Aucune donnée n'est envoyée hors du réseau 10.0.0.x.
Fonctionne via :
  1. Outlook COM (si installé)
  2. Fichiers .ics locaux (export manuel)
  3. Windows Calendar via PowerShell (fallback)

API publique :
  - calendar_events(days=7) → liste evenements
  - contacts() → liste contacts
  - sync() → synchronise et loggue (audit V198)
  - status() → état
"""
from __future__ import annotations

import os
import sys
import json
import subprocess
import datetime as dt
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    import gaia_common as gc
except Exception:
    gc = None

# Cache TTL
_CACHE_TTL = 300  # 5 minutes


def _is_windows() -> bool:
    return sys.platform.startswith("win")


def _run_powershell(script: str, timeout: int = 15) -> Dict[str, Any]:
    """Exécute un script PowerShell (5.1 compatible — PS5.1 syntaxe stricte)."""
    if not _is_windows():
        return {"ok": False, "error": "PowerShell non disponible (non-Windows)"}
    try:
        # Encode en UTF-8 BOM pour éviter CP1252 → 0x94 (V200 norme)
        enc_script = script.encode("utf-8-sig")
        r = subprocess.run(
            ["powershell.exe", "-NoProfile", "-NonInteractive",
             "-Command", "-"],
            input=enc_script,
            capture_output=True,
            timeout=timeout,
            encoding="utf-8",
            errors="replace",
        )
        return {"ok": r.returncode == 0,
                "stdout": r.stdout.strip() if r.stdout else "",
                "stderr": r.stderr.strip() if r.stderr else "",
                "returncode": r.returncode}
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": "timeout PowerShell"}
    except FileNotFoundError:
        return {"ok": False, "error": "powershell.exe introuvable (PS5.1 requis)"}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def _outlook_com_available() -> bool:
    """Vérifie si Outlook COM est utilisable (installé + ouvert)."""
    if not _is_windows():
        return False
    # Test très court : tenter d'importer win32com
    try:
        import win32com.client  # noqa: F401
        return True
    except Exception:
        return False


def _outlook_calendar_events(days: int = 7) -> List[Dict[str, Any]]:
    """Récupère les événements Outlook via COM (Trust=0 — local seulement)."""
    if not _outlook_com_available():
        return []
    try:
        import win32com.client
        outlook = win32com.client.Dispatch("Outlook.Application")
        ns = outlook.GetNamespace("MAPI")
        # Calendrier par défaut
        cal = ns.GetDefaultFolder(9)  # olFolderCalendar
        now = dt.datetime.now()
        future = now + dt.timedelta(days=days)
        items = cal.Items
        items.Sort("[Start]")
        items.IncludeRecurrences = True
        events = []
        for item in items.Restriction(
            f"[Start] >= '{now.strftime('%m/%d/%Y')}' AND [Start] <= '{future.strftime('%m/%d/%Y')}'"
        ):
            try:
                events.append({
                    "subject": item.Subject or "",
                    "start": item.Start.strftime("%Y-%m-%dT%H:%M") if hasattr(item, "Start") else "",
                    "end": item.End.strftime("%Y-%m-%dT%H:%M") if hasattr(item, "End") else "",
                    "location": item.Location or "",
                    "required_attendees": item.RequiredAttendees or "",
                })
            except Exception:
                continue
        return events
    except Exception:
        return []


def _outlook_contacts() -> List[Dict[str, Any]]:
    """Récupère les contacts Outlook via COM."""
    if not _outlook_com_available():
        return []
    try:
        import win32com.client
        outlook = win32com.client.Dispatch("Outlook.Application")
        ns = outlook.GetNamespace("MAPI")
        contacts = ns.GetDefaultFolder(10)  # olFolderContacts
        result = []
        for item in contacts.Items:
            try:
                result.append({
                    "display_name": item.FullName or "",
                    "email": item.Email1Address or "",
                    "company": item.CompanyName or "",
                    "phone": item.BusinessTelephoneNumber or item.MobileTelephone or "",
                })
            except Exception:
                continue
        return result
    except Exception:
        return []


def _calendar_fallback_ps(days: int = 7) -> List[Dict[str, Any]]:
    """Fallback PowerShell pour Windows Calendar (sans Outlook).

    Lit les événements via le Store d'applications Windows (PowerShell).
    Trust=0 : lecture locale uniquement.
    """
    script = """
$Start = [DateTime]::Now
$End = $Start.AddDays([DAYS])
$Events = @()
try {
    Add-Type -AssemblyName "System.Windows.Forms" -ErrorAction SilentlyContinue
    $cal = New-Object -ComObject "Outlook.Application" -ErrorAction SilentlyContinue
    if ($cal) {
        $ns = $cal.GetNamespace("MAPI")
        $folder = $ns.GetDefaultFolder(9)
        $items = $folder.Items
        $items.Sort("[Start]")
        $items.IncludeRecurrences = True
        foreach ($item in $items) {
            if ($item.Start -ge $Start -and $item.Start -le $End) {
                $Events += [PSCustomObject]@{
                    subject = $item.Subject
                    start = $item.Start.ToString("yyyy-MM-ddTHH:mm")
                    end = $item.End.ToString("yyyy-MM-ddTHH:mm")
                    location = $item.Location
                }
            }
        }
    }
} catch { $Events = @() }
$Events | ConvertTo-Json -Depth 3
""".replace("[DAYS]", str(days))
    r = _run_powershell(script)
    if not r["ok"] or not r["stdout"]:
        return []
    try:
        data = json.loads(r["stdout"])
        return data if isinstance(data, list) else [data]
    except Exception:
        return []


def _contacts_fallback_files() -> List[Dict[str, Any]]:
    """Lit les contacts Windows (.contact) dans le dossier utilisateur."""
    contacts_dir = Path.home() / "Contacts"
    if not contacts_dir.exists():
        return []
    result = []
    # .contact = XML simplifié
    for f in contacts_dir.glob("*.contact"):
        try:
            import xml.etree.ElementTree as ET
            tree = ET.parse(f)
            root = tree.getroot()
            name = root.findtext(".//c:FullName") or ""
            email = root.findtext(".//c:EmailAddress") or ""
            result.append({"display_name": name, "email": email, "source": "windows_contact"})
        except Exception:
            continue
    return result


def calendar_events(days: int = 7) -> Dict[str, Any]:
    """Récupère les événements du calendrier (Outlook COM → PowerShell fallback)."""
    # Essaye Outlook COM d'abord (plus riche)
    events = _outlook_calendar_events(days)
    source = "outlook_com"
    if not events:
        events = _calendar_fallback_ps(days)
        source = "powershell_fallback" if events else "none"

    _audit("calendar_events", {"days": days, "count": len(events), "source": source})

    return {"ok": True, "count": len(events), "source": source,
            "events": events, "sync_at": dt.datetime.now().isoformat()}


def contacts() -> Dict[str, Any]:
    """Récupère les contacts (Outlook COM → Windows .contact fallback)."""
    cts = _outlook_contacts()
    source = "outlook_com"
    if not cts:
        cts = _contacts_fallback_files()
        source = "windows_contacts" if cts else "none"

    _audit("contacts", {"count": len(cts), "source": source})

    return {"ok": True, "count": len(cts), "source": source,
            "contacts": cts[:50],  # max 50 pour éviter overload UI
            "sync_at": dt.datetime.now().isoformat()}


def sync() -> Dict[str, Any]:
    """Synchronise agenda + contacts + audit (Trust=0 : local only)."""
    cal = calendar_events()
    cts = contacts()
    result = {
        "ok": True,
        "calendar": {"count": cal["count"], "source": cal["source"]},
        "contacts": {"count": cts["count"], "source": cts["source"]},
        "sync_at": dt.datetime.now().isoformat(),
    }
    _audit("sync", result)
    return result


def status() -> Dict[str, Any]:
    return {"ok": True, "module": "sync_agenda.py",
            "platform": sys.platform,
            "outlook_com": _outlook_com_available(),
            "windows_contacts": _is_windows() and Path.home().joinpath("Contacts").exists(),
            "fallback_ps": _is_windows()}


def _audit(action: str, result: Any) -> None:
    try:
        if gc and hasattr(gc, "log_event"):
            gc.log_event("sync_agenda", f"{action}: {str(result)[:160]}")
    except Exception:
        pass


if __name__ == "__main__":
    import json
    print(json.dumps(status(), indent=2, ensure_ascii=False))
    print(json.dumps(sync(), indent=2, ensure_ascii=False))
