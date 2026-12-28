from __future__ import annotations

from pathlib import Path

import yaml

TASKS = Path(__file__).resolve().parents[1] / "roles/phpipam/tasks/main.yml"


def test_a_run_does_not_touch_an_initialized_database_folder() -> None:
    folder = "{{ phpipam_mariadb_data_dir }}"
    files = [task for task in yaml.safe_load(TASKS.read_text(encoding="utf-8")) if "ansible.builtin.file" in task]
    (create,) = [task for task in files if folder in [task["ansible.builtin.file"]["path"], *task.get("loop", [])]]
    assert create["when"] == "not phpipam_mariadb_initialized.stat.exists"
