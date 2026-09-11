#!/usr/bin/env python3
"""Test script for 10 critical Gaia-Opal features."""
import sys
import os
from datetime import datetime

# Setup path
ROOT = r"C:\Users\sangoku\Gaia-Supervisor"
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "modules"))
sys.path.insert(0, os.path.join(ROOT, "core"))
sys.path.insert(0, os.path.join(ROOT, "ui"))
sys.path.insert(0, os.path.join(ROOT, "apps"))

# Results storage
results = []

def log_result(test_name, passed, detail=""):
    """Log a test result with timestamp."""
    ts = datetime.now().isoformat()
    status = "PASS" if passed else "FAIL"
    entry = {
        "test": test_name,
        "status": status,
        "timestamp": ts,
        "detail": detail
    }
    results.append(entry)
    print(f"[{ts}] {status}: {test_name} - {detail}")
    return passed

# ═══════════════════════════════════════════════════════════════════
# Test 1: GaiaChatPanel instanciable
# ═══════════════════════════════════════════════════════════════════
print("\n" + "="*60)
print("TEST 1: GaiaChatPanel instanciable")
print("="*60)
try:
    from PyQt6.QtWidgets import QApplication
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)
    
    from core.gaia_chat import GaiaChatPanel
    panel = GaiaChatPanel()
    log_result("GaiaChatPanel instanciable", True, f"Instance: {type(panel).__name__}")
except Exception as e:
    log_result("GaiaChatPanel instanciable", False, f"Error: {str(e)}")

# ═══════════════════════════════════════════════════════════════════
# Test 2: provider_manager charge 19 providers
# ═══════════════════════════════════════════════════════════════════
print("\n" + "="*60)
print("TEST 2: provider_manager charge 19 providers")
print("="*60)
try:
    from modules.provider_manager import SUPPORTED_PROVIDERS
    count = len(SUPPORTED_PROVIDERS)
    expected = 19
    log_result("provider_manager 19 providers", count == expected, 
               f"Found {count} providers (expected {expected})")
except Exception as e:
    log_result("provider_manager 19 providers", False, f"Error: {str(e)}")

# ═══════════════════════════════════════════════════════════════════
# Test 3: rag_docs.index_info() retourne dict avec count
# ═══════════════════════════════════════════════════════════════════
print("\n" + "="*60)
print("TEST 3: rag_docs.index_info() retourne dict avec count")
print("="*60)
try:
    from modules.rag_docs import index_info
    info = index_info()
    has_count = isinstance(info, dict) and "count" in info
    log_result("rag_docs.index_info() dict+count", has_count,
               f"Type: {type(info).__name__}, has 'count': {'count' in info if isinstance(info, dict) else 'N/A'}")
except Exception as e:
    log_result("rag_docs.index_info() dict+count", False, f"Error: {str(e)}")

# ═══════════════════════════════════════════════════════════════════
# Test 4: network_devices.wifi_networks() retourne dict ok
# ═══════════════════════════════════════════════════════════════════
print("\n" + "="*60)
print("TEST 4: network_devices.wifi_networks() retourne dict ok")
print("="*60)
try:
    from modules.network_devices import wifi_networks
    result = wifi_networks()
    is_ok = isinstance(result, dict) and result.get("ok") is True
    log_result("network_devices.wifi_networks() ok", is_ok,
               f"Type: {type(result).__name__}, ok={result.get('ok') if isinstance(result, dict) else 'N/A'}")
except Exception as e:
    log_result("network_devices.wifi_networks() ok", False, f"Error: {str(e)}")

# ═══════════════════════════════════════════════════════════════════
# Test 5: usb_watch.scan() retourne dict ok
# ═══════════════════════════════════════════════════════════════════
print("\n" + "="*60)
print("TEST 5: usb_watch.scan() retourne dict ok")
print("="*60)
try:
    from modules.usb_watch import scan
    result = scan()
    is_ok = isinstance(result, dict) and result.get("ok") is True
    log_result("usb_watch.scan() ok", is_ok,
               f"Type: {type(result).__name__}, ok={result.get('ok') if isinstance(result, dict) else 'N/A'}")
except Exception as e:
    log_result("usb_watch.scan() ok", False, f"Error: {str(e)}")

# ═══════════════════════════════════════════════════════════════════
# Test 6: bluetooth_devices.bt_scan() retourne dict ok
# ═══════════════════════════════════════════════════════════════════
print("\n" + "="*60)
print("TEST 6: bluetooth_devices.bt_scan() retourne dict ok")
print("="*60)
try:
    from modules.bluetooth_devices import bt_scan
    result = bt_scan()
    is_ok = isinstance(result, dict) and result.get("ok") is True
    log_result("bluetooth_devices.bt_scan() ok", is_ok,
               f"Type: {type(result).__name__}, ok={result.get('ok') if isinstance(result, dict) else 'N/A'}")
except Exception as e:
    log_result("bluetooth_devices.bt_scan() ok", False, f"Error: {str(e)}")

# ═══════════════════════════════════════════════════════════════════
# Test 7: gaia_rust_bridge.is_rust_available() retourne bool
# ═══════════════════════════════════════════════════════════════════
print("\n" + "="*60)
print("TEST 7: gaia_rust_bridge.is_rust_available() retourne bool")
print("="*60)
try:
    from modules.gaia_rust_bridge import is_rust_available
    result = is_rust_available()
    is_bool = isinstance(result, bool)
    log_result("gaia_rust_bridge.is_rust_available() bool", is_bool,
               f"Type: {type(result).__name__}, value={result}")
except Exception as e:
    log_result("gaia_rust_bridge.is_rust_available() bool", False, f"Error: {str(e)}")

# ═══════════════════════════════════════════════════════════════════
# Test 8: DLL/SO existent
# ═══════════════════════════════════════════════════════════════════
print("\n" + "="*60)
print("TEST 8: DLL/SO existent")
print("="*60)
try:
    dll_path = os.path.join(ROOT, "modules", "gaia_network.dll")
    so_path = os.path.join(ROOT, "modules", "libgaia_network.so")
    dll_exists = os.path.isfile(dll_path)
    so_exists = os.path.isfile(so_path)
    both_exist = dll_exists and so_exists
    log_result("DLL/SO existent", both_exist,
               f"DLL: {dll_exists} ({dll_path}), SO: {so_exists} ({so_path})")
except Exception as e:
    log_result("DLL/SO existent", False, f"Error: {str(e)}")

# ═══════════════════════════════════════════════════════════════════
# Test 9: list_apps() retourne 34
# ═══════════════════════════════════════════════════════════════════
print("\n" + "="*60)
print("TEST 9: list_apps() retourne 34")
print("="*60)
try:
    from apps.registry import list_apps
    apps = list_apps()
    count = len(apps)
    expected = 34
    log_result("list_apps() retourne 34", count == expected,
               f"Found {count} apps (expected {expected})")
except Exception as e:
    log_result("list_apps() retourne 34", False, f"Error: {str(e)}")

# ═══════════════════════════════════════════════════════════════════
# Test 10: color_constants contient C_ACCENT=#B87333
# ═══════════════════════════════════════════════════════════════════
print("\n" + "="*60)
print("TEST 10: color_constants contient C_ACCENT=#B87333")
print("="*60)
try:
    from ui.color_constants import C_ACCENT
    expected = "#B87333"
    matches = C_ACCENT.upper() == expected.upper()
    log_result("color_constants C_ACCENT=#B87333", matches,
               f"C_ACCENT={C_ACCENT} (expected {expected})")
except Exception as e:
    log_result("color_constants C_ACCENT=#B87333", False, f"Error: {str(e)}")

# ═══════════════════════════════════════════════════════════════════
# RAPPORT FINAL
# ═══════════════════════════════════════════════════════════════════
print("\n" + "="*60)
print("RAPPORT FINAL")
print("="*60)

passed = sum(1 for r in results if r["status"] == "PASS")
failed = sum(1 for r in results if r["status"] == "FAIL")
total = len(results)

print(f"\nTotal: {total} | Passed: {passed} | Failed: {failed}")
print("\nDetails:")
for r in results:
    print(f"  [{r['status']}] {r['test']}: {r['detail']}")

# JSON output for machine validation
import json
report = {
    "total": total,
    "passed": passed,
    "failed": failed,
    "results": results
}
print("\n" + "="*60)
print("JSON REPORT:")
print("="*60)
print(json.dumps(report, indent=2, ensure_ascii=False))
