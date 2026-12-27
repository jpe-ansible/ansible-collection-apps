"""The role refuses to put the archives anywhere but a mount point of its own.

Runs the role's own check against this machine: a directory that really is a
mount point passes, an ordinary directory on the root filesystem does not.
"""

import os
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
TASKS = ROOT / "roles" / "nomad" / "tasks" / "mount_check.yml"
MESSAGE = "is not a mount point of its own"


def _run(tmp_path, data_dir: str) -> subprocess.CompletedProcess:
    playbook = tmp_path / "mount_check.yml"
    playbook.write_text(yaml.safe_dump([{
        "hosts": "localhost",
        "connection": "local",
        "gather_facts": False,
        "tasks": [{"ansible.builtin.include_tasks": str(TASKS)}],
        "vars": {"nomad_data_dir": data_dir},
    }]), encoding="utf-8")
    return subprocess.run(
        [shutil.which("ansible-playbook"), "-i", "localhost,", str(playbook)],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
        env={**os.environ, "ANSIBLE_LOCAL_TEMP": str(tmp_path / "ansible-tmp")},
    )


def _a_mount_point():
    """A directory whose device differs from its parent's, or None."""
    try:
        lines = Path("/proc/self/mountinfo").read_text(encoding="utf-8").splitlines()
    except OSError:
        return None
    for line in lines:
        target = line.split()[4]
        if target == "/":
            continue
        try:
            if os.stat(target).st_dev != os.stat(os.path.dirname(target)).st_dev:
                return target
        except OSError:
            continue
    return None


@pytest.mark.skipif(shutil.which("ansible-playbook") is None, reason="ansible-playbook is not on PATH")
@pytest.mark.parametrize("path_kind", ["ordinary", "missing"])
def test_a_path_that_is_not_its_own_mount_point_is_refused(tmp_path, path_kind):
    path = tmp_path / ("archives" if path_kind == "ordinary" else "not-there")
    if path_kind == "ordinary":
        path.mkdir()
        if os.stat(path).st_dev != os.stat(tmp_path).st_dev:
            pytest.skip("the temporary directory is itself a mount point here")
    result = _run(tmp_path, str(path))
    assert result.returncode != 0, result.stdout
    assert MESSAGE in result.stdout + result.stderr


@pytest.mark.skipif(shutil.which("ansible-playbook") is None, reason="ansible-playbook is not on PATH")
def test_a_mount_point_of_its_own_is_accepted(tmp_path):
    mount_point = _a_mount_point()
    if mount_point is None:
        pytest.skip("this machine has no mount point below the root to test with")
    result = _run(tmp_path, mount_point)
    assert result.returncode == 0, result.stdout + result.stderr
