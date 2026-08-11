import sys
sys.path.insert(0, r"C:\Users\sangoku\Documents\Gaia-Opal-Work")

from modules_transition.v401_to_v500.module_v410 import (
    build_artifact,
    run_tests,
    deploy_release,
)

def test_build_artifact():
    result = build_artifact("/tmp", "/out")
    assert "status" in result

def test_run_tests():
    result = run_tests("tests/")
    assert "status" in result

def test_deploy_release():
    result = deploy_release("v1.0", "staging")
    assert result["status"] == "deployed"

def main():
    print(f"All tests for module_v410")

if __name__ == "__main__":
    main()
