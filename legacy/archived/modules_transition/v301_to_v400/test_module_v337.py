import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from modules_transition.v301_to_v400.module_v337 import (
    plan_task,
    memory_update,
    predict_schedule,
)

def test_plan_task():
    subtasks = plan_task("build web app frontend backend", [])
    assert len(subtasks) >= 1

def test_memory_update():
    mem = memory_update({}, "test context")
    assert "history" in mem

def test_predict_schedule():
    tasks = [{"name": "task1", "est": 2.0}]
    result = predict_schedule(tasks, {"start_time": 0})
    assert len(result) == 1

def main():
    print(f"All tests for module_v337")

if __name__ == "__main__":
    main()
