import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from modules_transition.v301_to_v400.module_v306 import (
    select_model,
    route_resources,
    optimize_placement,
)

def test_select_model():
    result = select_model("analyzing data", ["model-a", "model-b"])
    assert result in ["model-a", "model-b"]

def test_route_resources():
    req = {"compute": 2.0, "gpu": False, "memory": 8.0}
    pool = {"max_memory": 16.0, "gpu_available": True}
    result = route_resources(req, pool)
    assert result["status"] == "ok"

def test_optimize_placement():
    mods = [{"needs_gpu": True, "needs_memory": 4.0, "compute": 1.0}]
    constraints = {"gpu_available": True, "memory_limit": 16.0}
    result = optimize_placement(mods, constraints)
    assert len(result) == 1

def main():
    print(f"All tests for module_v306")

if __name__ == "__main__":
    main()
