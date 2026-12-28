"""Protects converge cleanup for the retired Nautobot inventory job and schedule."""

import yaml

from health_probes_check_mode_support import _tasks_in, role_file


def _tasks(relative_path):
    content = role_file(relative_path).read_text(encoding="utf-8")
    return list(_tasks_in(yaml.safe_load(content)))


def test_retired_inventory_job_and_schedule_are_removed():
    main_tasks = _tasks("roles/nautobot/tasks/main.yml")
    job_retirement = next(
        task for task in main_tasks if task.get("name") == "Remove retired Nautobot job and contract"
    )
    assert job_retirement["ansible.builtin.file"]["state"] == "absent"
    assert job_retirement["ansible.builtin.file"]["path"] == "{{ item }}"
    assert job_retirement["tags"] == ["nautobot_jobs"]
    assert job_retirement["loop"] == [
        "{{ nautobot_jobs_root }}/export_nautobot.py",
        "{{ nautobot_root }}/contracts",
    ]
    deployment = next(
        task for task in main_tasks if task.get("name") == "Deploy the SSoT/onboarding jobs into JOBS_ROOT"
    )
    assert main_tasks.index(job_retirement) < main_tasks.index(deployment)

    bringup_tasks = _tasks("roles/nautobot/tasks/application_bringup.yml")
    schedule_retirement = next(
        task for task in bringup_tasks if task.get("name") == "Remove the retired inventory schedule"
    )
    assert schedule_retirement["ansible.builtin.shell"]["stdin"] == (
        'from nautobot.extras.models import ScheduledJob\n'
        'deleted, _ = ScheduledJob.objects.filter(name="export-nautobot-daily").delete()\n'
        'print(f"SCHEDULE_REMOVED={deleted}")\n'
    )
    assert schedule_retirement["ansible.builtin.shell"]["executable"] == "/bin/bash"
    assert schedule_retirement["become_user"] == "{{ nautobot_user }}"
    assert schedule_retirement["changed_when"] == (
        "'SCHEDULE_REMOVED=0' not in nautobot_schedule.stdout"
    )
