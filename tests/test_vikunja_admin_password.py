"""A changed admin password reaches an admin that already exists."""

from ansible.parsing.dataloader import DataLoader
from ansible.template import Templar, trust_as_template
from app_agent_helpers import ROOT, _task_tree, _yaml
import pytest

TASKS = _task_tree(_yaml(str(ROOT / "roles/vikunja/tasks/main.yml")))
RESET = next(task for task in TASKS if task.get("name") == "Set the stored password for the Vikunja admin")


@pytest.mark.parametrize(
    ("answer", "resets"),
    [
        ({"status": 200, "json": {"token": "example"}}, False),
        ({"status": 403, "json": {"code": 1011}}, True),
        ({"status": 403, "json": {"code": 1020}}, False),
        ({"skipped": True}, False),
    ],
)
def test_only_a_refused_password_resets_it(answer, resets):
    templar = Templar(loader=DataLoader(), variables={"vikunja_admin_sign_in": answer})
    assert templar.template(trust_as_template("{{ " + RESET["when"] + " }}")) is resets
