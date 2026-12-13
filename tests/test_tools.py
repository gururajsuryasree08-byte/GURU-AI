from guru.tools import calculator, task_plan

def test_calculator():
    assert calculator("(12 + 8) * 2")["result"] == 40

def test_plan_has_steps():
    assert len(task_plan("Prepare for an exam")["steps"]) >= 3
