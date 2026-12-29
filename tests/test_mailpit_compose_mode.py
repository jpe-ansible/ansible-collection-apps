from __future__ import annotations

import os
import shutil
import stat
import subprocess
import sys

import yaml

from app_agent_helpers import ROOT, _task, _yaml


def test_mailpit_compose_file_is_readable_only_by_its_privileged_deployer(tmp_path):
    task = _task(_yaml("roles/mailpit_docker/tasks/main.yml"), "Deploy Mailpit docker-compose template")
    template = task["ansible.builtin.template"]
    assert (template["owner"], template["group"]) == ("root", "root")
    destination = tmp_path / "docker-compose.yml"
    template["src"] = str(ROOT / "roles/mailpit_docker/templates/docker-compose.yml.j2")
    template["dest"] = str(destination)
    template.pop("owner", None)
    template.pop("group", None)
    task.pop("notify", None)

    playbook = tmp_path / "mailpit-compose.yml"
    playbook.write_text(
        yaml.safe_dump(
            [
                {
                    "hosts": "localhost",
                    "gather_facts": False,
                    "vars": {
                        "mailpit_docker_image": "axllent/mailpit:test",
                        "mailpit_docker_container_name": "mailpit-test",
                        "mailpit_docker_smtp_port": 1025,
                        "mailpit_docker_web_port": 8025,
                        "mailpit_docker_data_dir": str(tmp_path),
                        "mailpit_docker_relay_host": "smtp.example.test",
                        "mailpit_docker_relay_port": "587",
                        "mailpit_docker_relay_username": "fixture-user",
                        "mailpit_docker_relay_password": "fixture-relay-secret",
                        "mailpit_docker_relay_starttls": True,
                        "mailpit_docker_relay_all": False,
                        "ansible_python_interpreter": sys.executable,
                    },
                    "tasks": [task],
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

    assert result.returncode == 0, "Mailpit template fixture did not complete"
    assert stat.S_IMODE(destination.stat().st_mode) == 0o600
    assert "fixture-relay-secret" in destination.read_text(encoding="utf-8")
