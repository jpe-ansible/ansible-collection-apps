"""Write-result assertions that cannot run in Ansible check mode."""

import pytest
import yaml

from health_probes_check_mode_support import _tasks_in, role_file

WRITE_RESULT_ASSERTIONS = (
    (
        "roles/nautobot/tasks/application_bringup.yml",
        "Assert the export schedule was reconciled",
        "Schedule the export Job via celery beat",
        "nautobot_schedule",
        "ansible.builtin.shell",
        None,
        (),
    ),
)


@pytest.mark.parametrize(
    (
        "relative_path",
        "assertion_name",
        "writer_name",
        "register_name",
        "module_name",
        "method",
        "preserved_conditions",
    ),
    WRITE_RESULT_ASSERTIONS,
)
def test_write_result_assertions_skip_check_mode(
    relative_path,
    assertion_name,
    writer_name,
    register_name,
    module_name,
    method,
    preserved_conditions,
):
    tasks = yaml.safe_load(role_file(relative_path).read_text(encoding="utf-8"))
    task_by_name = {task.get("name"): task for task in _tasks_in(tasks)}

    assertion = task_by_name[assertion_name]
    when = assertion.get("when", "")
    conditions = when if isinstance(when, list) else [when]

    assert "not ansible_check_mode" in conditions
    assert all(condition in conditions for condition in preserved_conditions)
    assert "ansible.builtin.assert" in assertion or "ansible.builtin.fail" in assertion

    writer = task_by_name[writer_name]
    assert writer.get("register") == register_name
    assert module_name in writer
    assert writer.get("check_mode") is not False
    if method:
        assert writer[module_name].get("method") == method
