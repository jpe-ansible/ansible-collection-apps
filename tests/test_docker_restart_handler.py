"""The docker_engine role owns the guarded restart of Docker."""

import yaml

from health_probes_check_mode_support import REPO


def test_no_role_shadows_the_guarded_docker_restart():
    # Ansible runs the last handler of a name, so one here replaces the dependency's.
    shadowing = [
        path.parts[-3]
        for path in (REPO / "roles").glob("*/handlers/main.yml")
        for handler in yaml.safe_load(path.read_text(encoding="utf-8")) or []
        if handler.get("name") == "Restart docker"
    ]
    assert not shadowing
