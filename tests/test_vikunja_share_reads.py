"""Share-read caching and write batching against a Vikunja stand-in."""

import json
import os
import re
import shutil
import subprocess
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote, urlsplit

import pytest
import yaml

from app_agent_helpers import ROOT


PROJECTS = [
    {"id": 10, "title": "Project 10", "owner": {"username": "owner"}, "parent_project_id": 0},
    {"id": 11, "title": "Project 11", "owner": {"username": "owner"}, "parent_project_id": 0},
    {"id": 12, "title": "Project 12", "owner": {"username": "owner"}, "parent_project_id": 0},
]
ACCOUNTS = ["agent-a", "agent-b"]
CHANGED_SHARES = {
    "agent-a": {11: 0, 12: 1},
    "agent-b": {10: 1, 11: 1, 12: 1},
}
EQUAL_SHARES = {name: {10: 1, 11: 1, 12: 1} for name in ACCOUNTS}
EXPECTED_CHANGES = [
    ("PUT", "/api/v1/projects/10/users", {"username": "agent-a", "permission": 1}),
    ("POST", "/api/v1/projects/11/users/agent-a", {"username": "agent-a", "permission": 1}),
]


def _run(tmp_path, initial_shares, accounts=None, allowlist=None, projects=None, paged_projects=()):
    accounts = ACCOUNTS if accounts is None else accounts
    projects = PROJECTS if projects is None else projects
    state = {
        "shares": {username: dict(projects) for username, projects in initial_shares.items()},
        "logins": [],
        "user_reads": [],
        "project_reads": [],
        "permission_reads": [],
        "writes": [],
        "tokens": {},
    }

    class Vikunja(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def _answer(self, value, headers=None):
            data = json.dumps(value).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            for name, item in (headers or {}).items():
                self.send_header(name, str(item))
            self.end_headers()
            self.wfile.write(data)

        def _user(self):
            token = self.headers.get("Authorization", "").removeprefix("Bearer ")
            return state["tokens"].get(token, "")

        def do_GET(self):
            path = urlsplit(self.path).path
            user = self._user()
            if path == "/api/v1/projects":
                state["project_reads"].append(user)
                visible = projects if user == "owner" else [
                    project for project in projects if project["id"] in state["shares"].get(user, {})
                ]
                self._answer(visible, {"x-pagination-total-pages": 1})
                return
            match = re.fullmatch(r"/api/v1/projects/(\d+)/users", path)
            if match:
                project_id = int(match.group(1))
                state["user_reads"].append(project_id)
                users = [
                    {"username": username, "permission": rights[project_id]}
                    for username, rights in state["shares"].items()
                    if project_id in rights
                ]
                pages = 2 if project_id in paged_projects else 1
                self._answer(users, {"x-pagination-total-pages": pages})
                return
            match = re.fullmatch(r"/api/v1/projects/(\d+)", path)
            if match:
                project_id = int(match.group(1))
                state["permission_reads"].append((user, project_id))
                self._answer({"id": project_id}, {"x-max-permission": state["shares"][user][project_id]})
                return
            if path == "/api/v1/teams":
                self._answer([], {"x-pagination-total-pages": 1})
                return
            self.send_error(404)

        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", "0"))))
            if urlsplit(self.path).path == "/api/v1/login":
                username = body["username"]
                state["logins"].append(username)
                token = f"{username}-{len(state['logins'])}"
                state["tokens"][token] = username
                self._answer({"token": token})
                return
            match = re.fullmatch(r"/api/v1/projects/(\d+)/users/([^/]+)", urlsplit(self.path).path)
            if match:
                project_id = int(match.group(1))
                username = unquote(match.group(2))
                state["shares"].setdefault(username, {})[project_id] = int(body["permission"])
                state["writes"].append(("POST", urlsplit(self.path).path, body))
                self._answer({})
                return
            self.send_error(404)

        def do_PUT(self):
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", "0"))))
            match = re.fullmatch(r"/api/v1/projects/(\d+)/users", urlsplit(self.path).path)
            if match:
                project_id = int(match.group(1))
                state["shares"].setdefault(body["username"], {})[project_id] = int(body["permission"])
                state["writes"].append(("PUT", urlsplit(self.path).path, body))
                self._answer({})
                return
            self.send_error(404)

        def do_DELETE(self):
            match = re.fullmatch(r"/api/v1/projects/(\d+)/users/([^/]+)", urlsplit(self.path).path)
            if match:
                project_id = int(match.group(1))
                username = unquote(match.group(2))
                state["shares"].get(username, {}).pop(project_id, None)
                state["writes"].append(("DELETE", urlsplit(self.path).path, {}))
                self._answer({})
                return
            self.send_error(404)

    server = ThreadingHTTPServer(("127.0.0.1", 0), Vikunja)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    tiers = [
        {
            "id": username,
            "username": username,
            "password_field": f"{username}_password",
            "project_allowlist": allowlist or [project["id"] for project in projects],
            "share_permission": 1,
        }
        for username in accounts
    ]
    playbook = tmp_path / "share-reads.yml"
    playbook.write_text(
        yaml.safe_dump(
            [{
                "hosts": "localhost",
                "connection": "local",
                "gather_facts": False,
                "vars": {
                    "ansible_python_interpreter": "auto_silent",
                    "vikunja_port": server.server_port,
                    "vikunja_mcp_url": f"http://127.0.0.1:{server.server_port}/api/v1",
                    "vikunja_api_timeout": 3,
                    "vikunja_login_retries": 2,
                    "vikunja_login_retry_delay": 0,
                    "vikunja_project_share_owner_password_map": {"owner": "pw-owner"},
                    "vikunja_operator_share_owner_usernames": ["owner"],
                    "vikunja_agent_passwords": {tier["password_field"]: "pw" for tier in tiers},
                    "vikunja_agent_project_catalog": projects,
                },
                "tasks": [{
                    "ansible.builtin.include_role": {
                        "name": "vikunja",
                        "tasks_from": "agent_tier_reconcile.yml",
                    },
                    "loop": tiers,
                    "loop_control": {
                        "loop_var": "vikunja_agent_tier",
                        "label": "{{ vikunja_agent_tier.username }}",
                    },
                }],
            }],
            sort_keys=False,
        ),
        encoding="utf-8",
    )
    local_temp = tmp_path / "ansible-tmp"
    local_temp.mkdir()
    try:
        run = subprocess.run(
            [shutil.which("ansible-playbook"), "-i", "localhost,", str(playbook)],
            cwd=tmp_path,
            capture_output=True,
            text=True,
            timeout=120,
            check=False,
            env={
                **os.environ,
                "ANSIBLE_ROLES_PATH": str(ROOT / "roles"),
                "ANSIBLE_LOCAL_TEMP": str(local_temp),
            },
        )
    finally:
        server.shutdown()
        server.server_close()
    return run, state


@pytest.mark.parametrize(
    ("initial_shares", "expected_owner_logins", "expected_writes", "expected_permission_reads"),
    [
        (CHANGED_SHARES, 1, EXPECTED_CHANGES, [("agent-a", 10), ("agent-a", 11), ("agent-a", 12)]),
        (EQUAL_SHARES, 1, [], []),
    ],
    ids=["one-grant-one-correction-one-equal", "no-differences"],
)
def test_owner_reads_are_cached_and_only_differences_are_written(
    tmp_path, initial_shares, expected_owner_logins, expected_writes, expected_permission_reads
):
    run, state = _run(tmp_path, initial_shares)

    assert run.returncode == 0, run.stdout + run.stderr
    assert sorted(state["user_reads"]) == [10, 11, 12]
    assert state["logins"].count("owner") == expected_owner_logins
    assert state["writes"] == expected_writes
    assert state["project_reads"].count("agent-a") == state["project_reads"].count("agent-b") == 2
    assert state["permission_reads"] == expected_permission_reads


def test_a_removed_share_reads_the_effective_rights_back(tmp_path):
    run, state = _run(tmp_path, {"agent-a": {10: 1, 11: 1, 12: 1}}, accounts=["agent-a"], allowlist=[10, 11])

    assert run.returncode == 0, run.stdout + run.stderr
    assert state["writes"] == [("DELETE", "/api/v1/projects/12/users/agent-a", {})]
    assert state["permission_reads"] == [("agent-a", 10), ("agent-a", 11)]


def test_a_paged_users_response_stops_before_share_writes(tmp_path):
    run, state = _run(tmp_path, CHANGED_SHARES, paged_projects={11})

    assert run.returncode != 0
    assert "more than one page of user shares" in run.stdout + run.stderr
    assert state["writes"] == []


def test_a_parent_outside_the_allowlist_stops_before_share_writes(tmp_path):
    projects = [
        PROJECTS[0],
        PROJECTS[1],
        PROJECTS[2] | {"parent_project_id": 11},
    ]
    run, state = _run(
        tmp_path,
        {"agent-a": {}, "agent-b": {}},
        accounts=["agent-a"],
        allowlist=[12],
        projects=projects,
    )

    assert run.returncode != 0
    assert "parent is outside its project allowlist" in run.stdout + run.stderr
    assert state["writes"] == []


def test_a_cycle_inside_the_allowlist_stops_before_share_writes(tmp_path):
    projects = [
        PROJECTS[0],
        PROJECTS[1] | {"parent_project_id": 12},
        PROJECTS[2] | {"parent_project_id": 11},
    ]
    run, state = _run(tmp_path, {"agent-a": {}}, accounts=["agent-a"], projects=projects)

    assert run.returncode != 0
    assert "cyclic parent chain" in run.stdout + run.stderr
    assert state["writes"] == []
