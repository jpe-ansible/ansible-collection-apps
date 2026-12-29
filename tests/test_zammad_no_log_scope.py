from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

from app_agent_helpers import ROOT, _task, _yaml


def test_zammad_shows_safe_task_results_and_redacts_database_credentials(tmp_path):
    configure = _task(_yaml("roles/zammad/tasks/main.yml"), "Configure Zammad")
    safe = _task(
        _yaml("roles/zammad/tasks/main/search_and_health.yml"),
        "Check whether the search index has already been built",
    )
    secret = _task(
        _yaml("roles/zammad/tasks/main/elasticsearch_and_package.yml"),
        "Template Zammad's database.yml (points at the shared external Postgres)",
    )

    configure.pop("become", None)
    configure["block"] = [safe, secret]
    configure["when"] = True

    secret_args = secret["ansible.builtin.template"]
    secret_args["src"] = str(ROOT / "roles/zammad/templates/database.yml.j2")
    secret_args["dest"] = str(tmp_path / "database.yml")
    secret_args.pop("owner", None)
    secret_args.pop("group", None)

    playbook = tmp_path / "zammad-no-log.yml"
    playbook.write_text(
        yaml.safe_dump(
            [
                {
                    "hosts": "localhost",
                    "gather_facts": False,
                    "vars": {
                        "zammad_root": str(tmp_path),
                        "zammad_db_host": "db.example.test",
                        "zammad_db_port": 5432,
                        "zammad_db_name": "zammad",
                        "zammad_db_user": "zammad",
                        "zammad_db_password": "fixture-database-secret",
                        "zammad_db_pool": 20,
                        "ansible_python_interpreter": sys.executable,
                    },
                    "tasks": [configure],
                }
            ],
            sort_keys=False,
        ),
        encoding="utf-8",
    )

    ansible_playbook = shutil.which("ansible-playbook")
    assert ansible_playbook is not None
    environment = {
        "PATH": os.environ.get("PATH", ""),
        "HOME": str(tmp_path),
        "ANSIBLE_LOCAL_TEMP": str(tmp_path),
    }
    result = subprocess.run(
        [ansible_playbook, "-i", "localhost,", "-c", "local", str(playbook)],
        cwd=ROOT,
        env=environment,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )

    assert result.returncode == 0, "Zammad task fixture did not complete"
    assert "exists: false" in result.stdout or '"exists": false' in result.stdout
    assert "fixture-database-secret" not in result.stdout
    assert "fixture-database-secret" in (tmp_path / "database.yml").read_text(encoding="utf-8")
