# Run from the repository root with: python3 -m pytest tests --ignore=tests/e2e -v
"""Each Hermes agent's own Vikunja board, resolved against a Vikunja stand-in."""

import json
import os
import shutil
import subprocess
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest
import yaml
from app_agent_helpers import ROOT, _login, _render, _vikunja_defaults

OWNER = {"username": "svc-mcp-rw"}
PROJECTS = [
    {"id": 64, "title": "Hermes", "owner": OWNER, "parent_project_id": 0},
    {"id": 66, "title": "Donna", "owner": OWNER, "parent_project_id": 0},
    {"id": 122, "title": "Example Guest", "owner": OWNER, "parent_project_id": 0},
    {"id": 7, "title": "Jarvis", "owner": {"username": "someone"}, "parent_project_id": 0},
    {"id": 8, "title": "Jarvis", "owner": OWNER, "parent_project_id": 64},
]
LOGINS = [_login("hermes", False), _login("duet", True)] + [
    _login(name, True) | {"consumer_class": "hermes"} for name in ("donna", "example-guest", "jarvis")]


def _roles(**extra):
    defaults = _vikunja_defaults() | {
        "vikunja_agent_roles_enabled": ["workstation", "hermes", "pepper", "triage"],
        "agent_callers_app_logins": LOGINS} | extra
    return defaults, _render(defaults["vikunja_agent_roles_active"], defaults)


def test_a_hermes_agent_reaches_its_own_board_and_the_checks_and_cannot_delete():
    defaults, rows = _roles()
    reach = {row["role"]: row for row in rows}
    assert reach["example-guest"]["project_permissions"] == {"example_guest_board": 1, "acceptance": 1}
    assert reach["donna"]["project_permissions"] == {"donna_board": 1, "acceptance": 1}
    assert reach["donna"]["permissions"] == reach["duet"]["permissions"]
    assert reach["duet"]["project_permissions"] == defaults["vikunja_agent_caller_scope"]["project_permissions"]


def test_only_a_role_that_names_its_own_board_has_one():
    defaults, rows = _roles()
    boards = _render(defaults["vikunja_agent_board_roles"], defaults | {"vikunja_agent_roles_active": rows})
    assert [row["role"] for row in boards] == ["hermes", "pepper", "donna", "example-guest", "jarvis"]


def _run(tmp_path, catalog, sets=None):
    """Run the board tasks; return the exit code, the write requests and the resulting project sets."""
    writes = []

    class Vikunja(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def _answer(self, value):
            data = json.dumps(value).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            self._answer([{"id": 1, "view_kind": "kanban"}] if "/64/" in self.path else [])

        def do_PUT(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            writes.append((self.path, body["title"]))
            self._answer({"id": 200 + len(writes), "title": body["title"], "parent_project_id": 0})

    server = ThreadingHTTPServer(("127.0.0.1", 0), Vikunja)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    sets_file = tmp_path / "sets.json"
    play = [{
        "hosts": "localhost", "connection": "local", "gather_facts": False,
        "vars": {
            "ansible_python_interpreter": "auto_silent",
            "vikunja_port": server.server_port,
            "vikunja_agent_roles_enabled": ["workstation", "hermes", "pepper", "triage"],
            "agent_callers_app_logins": LOGINS,
            "vikunja_agent_project_catalog": catalog,
            "vikunja_sessions": {"svc-mcp-rw": {"token": "test"}},
        } | ({"vikunja_agent_project_sets": sets} if sets else {}),
        "tasks": [
            {"ansible.builtin.include_role": {"name": "vikunja", "tasks_from": "agent_boards.yml", "public": True}},
            {"ansible.builtin.copy": {
                "dest": str(sets_file),
                "mode": "0600",
                "content": (
                    "{{ {'sets': vikunja_agent_project_sets, "
                    "'known': vikunja_agent_project_catalog | map(attribute='id') | list} | to_json }}"
                ),
            }},
        ],
    }]
    playbook = tmp_path / "boards.yml"
    playbook.write_text(yaml.safe_dump(play), encoding="utf-8")
    run = subprocess.run(
        [shutil.which("ansible-playbook"), "-i", "localhost,", str(playbook)], cwd=tmp_path, capture_output=True,
        text=True, timeout=120, check=False,
        env={**os.environ, "ANSIBLE_ROLES_PATH": str(ROOT / "roles"), "ANSIBLE_LOCAL_TEMP": str(tmp_path / "tmp")})
    server.shutdown()
    return run, writes, json.loads(sets_file.read_text()) if sets_file.exists() else None


def test_existing_boards_are_used_and_only_missing_ones_are_created(tmp_path):
    run, writes, result = _run(tmp_path, PROJECTS)
    assert run.returncode == 0, run.stdout
    assert [title for path, title in writes if path == "/api/v1/projects"] == ["Pepper", "Jarvis"]
    boards = {name: ids for name, ids in result["sets"].items() if name.endswith("_board")}
    assert (boards["hermes_board"], boards["donna_board"], boards["example_guest_board"]) == ([64], [66], [122])
    created = boards["pepper_board"] + boards["jarvis_board"]
    assert len(set(created)) == 2 and set(created) <= set(result["known"])
    # Every board but the one that has a kanban view gets one.
    assert sorted(path for path, title in writes if title == "Kanban") == sorted(
        f"/api/v1/projects/{number}/views" for number in [66, 122, *created])


@pytest.mark.parametrize("catalog", [
    PROJECTS[1:],
    [*PROJECTS, PROJECTS[2] | {"id": 123, "title": "example guest"}],
], ids=["declared-board-not-visible", "two-boards-with-the-title"])
def test_a_board_that_is_not_clear_stops_the_run_before_any_project_is_created(tmp_path, catalog):
    run, writes, dummy = _run(tmp_path, catalog)
    assert run.returncode != 0
    assert "is not clear" in run.stdout
    assert not [title for path, title in writes if path == "/api/v1/projects" and title in ("Hermes", "Example Guest")]
