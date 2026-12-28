"""Exercise the role's guard and rendered configuration without starting containers."""

import configparser
import os
import stat
import subprocess
from pathlib import Path

import pytest
import yaml

ROLE = Path(__file__).resolve().parents[1] / "roles/repo_mirror"
VARS = {
    "repo_mirror_forgejo_url": "https://example.invalid",
    "repo_mirror_github_username": "reader",
    "repo_mirror_admin_username": "keeper",
    "repo_mirror_admin_email": "keeper@example.invalid",
    "repo_mirror_admin_password": "first password",
    "repo_mirror_dashboard_password": "other password",
    "repo_mirror_github_token": "fixture-token",
    "repo_mirror_secret_key": "k" * 32,
    "repo_mirror_internal_token": "t" * 32,
    "repo_mirror_jwt_secret": "s" * 43,
    "repo_mirror_auth_secret": "a" * 32,
    "repo_mirror_encryption_secret": "e" * 32,
}


def _run(tmp, data, *args, **play):
    playbook = tmp / "check.yml"
    defaults = yaml.safe_load((ROLE / "defaults/main.yml").read_text())
    playbook.write_text(yaml.safe_dump([{
        "hosts": "localhost", "connection": "local", "gather_facts": False,
        "vars": {**defaults, **VARS, "repo_mirror_data_dir": str(data)}, **play,
    }]))
    result = subprocess.run(
        ["ansible-playbook", "-i", "localhost,", *args, str(playbook)],
        cwd=tmp, capture_output=True, text=True, timeout=90, check=False,
        env={**os.environ, "ANSIBLE_LOCAL_TEMP": str(tmp / "local")},
    )
    return result.returncode, result.stdout + result.stderr


@pytest.fixture(scope="module")
def project(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("mirror")
    data = tmp / "project"
    data.mkdir()
    # Exercise the file tasks as the test user, without Docker or privileged ownership.
    tasks = []
    for task in yaml.safe_load((ROLE / "tasks/main.yml").read_text()):
        action = task.get("ansible.builtin.template") or task.get("ansible.builtin.file")
        if action:
            action.update(owner=str(os.getuid()), group=str(os.getgid()))
            if "src" in action:
                action["src"] = str(ROLE / "templates" / action["src"])
            tasks.append(task)
    for run in range(2):
        rc, output = _run(tmp, data, tasks=tasks)
        assert rc == 0, output
        if run:
            assert "changed=0" in output, output
    return data


@pytest.fixture(scope="module")
def forgejo(project):
    config = configparser.ConfigParser()
    config.read_string("[DEFAULT]\n" + (project / "forgejo/custom/conf/app.ini").read_text())
    return config


@pytest.fixture(scope="module")
def mirror(project):
    return yaml.safe_load((project / "docker-compose.yml").read_text())["services"]["mirror"]


def test_sign_in_required_and_enrollment_closed(forgejo, mirror):
    assert forgejo.getboolean("security", "INSTALL_LOCK")
    assert forgejo.getboolean("service", "REQUIRE_SIGNIN_VIEW")
    assert forgejo.getboolean("service", "DISABLE_REGISTRATION")
    assert mirror["environment"]["AUTH_ALLOW_SIGNUP"] == "false"
    assert all(port.startswith("127.0.0.1:") for port in mirror["ports"])


def test_only_public_stars_up_to_the_size_limit_are_copied(mirror):
    env = mirror["environment"]
    assert env["AUTO_IMPORT_REPOS"] == "true"
    assert env["MIRROR_STARRED"] == env["AUTO_MIRROR_STARRED"] == "true"
    assert env["AUTO_MIRROR_REPOS"] == env["INCLUDE_PRIVATE"] == env["MIRROR_ORGANIZATIONS"] == "false"
    assert env.get("INCLUDE_PUBLIC", "true") == "true"
    assert int(env["STARRED_MAX_SIZE_MB"]) == 1024


def test_only_the_daily_change_check_schedules_pulls(forgejo, mirror):
    assert not forgejo.getboolean("cron.update_mirrors", "ENABLED")
    assert mirror["environment"]["SCHEDULE_INTERVAL"] == "24h"
    assert mirror["environment"]["SCHEDULE_SYNC_ONLY_CHANGED"] == "true"


def test_copies_survive_source_removal(mirror):
    env = mirror["environment"]
    assert env["CLEANUP_DELETE_IF_NOT_IN_GITHUB"] == env["CLEANUP_DELETE_FROM_GITEA"] == "false"


def test_only_private_files_receive_secrets(project):
    for path in ("docker-compose.yml", "forgejo.env", "forgejo/custom/conf/app.ini",
                 "forgejo/forgejo.db", "mirror/gitea-mirror.db"):
        assert stat.S_IMODE((project / path).stat().st_mode) == 0o600
    for path in project.rglob("*"):
        if path.is_file():
            content = path.read_text()
            assert VARS["repo_mirror_admin_password"] not in content
            assert VARS["repo_mirror_dashboard_password"] not in content
            if path.stat().st_mode & 0o077:
                assert all(value not in content for value in VARS.values())


@pytest.mark.parametrize("mounted", [False, True])
def test_check_mode_before_first_start_requires_a_mount(tmp_path, mounted):
    data = Path("/dev") if mounted else tmp_path
    assert (data.stat().st_dev != data.parent.stat().st_dev) == mounted
    rc, output = _run(tmp_path, data, "--check", roles=[str(ROLE)])
    if mounted:
        assert rc == 0 and "Render the Compose project" in output, output
    else:
        assert rc != 0 and "is not a mount point of its own" in output, output
