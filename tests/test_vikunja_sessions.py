"""Run the real Vikunja share and token tasks against a local stand-in."""

import json
import os
import shutil
import subprocess
import threading
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
TASKS = ROOT / "roles/vikunja/tasks"
PASSWORDS = {"first": "pw-first", "second": "pw-second"}
ACCOUNTS = ("first", "second")
PERMISSIONS = {"projects": ["read_all"]}


def _include(file, variables):
    return {
        "ansible.builtin.include_tasks": str(TASKS / file),
        "vars": variables,
    }


def _share(owner):
    return _include("share_owner_read.yml", {"vikunja_share_owner": owner})


def _token(owner):
    return _include(
        "mcp_token_one.yml",
        {
            "vikunja_mcp_user": {
                "username": owner,
                "password_field": owner,
                "token_field": "token",
                "title": f"token-{owner}",
                "permissions": PERMISSIONS,
            }
        },
    )


def _run(tmp_path, tasks, login_responses=None, sessions=None):
    """Run real task files; return the play result and the stand-in requests."""
    login_counts = Counter()
    requests = []
    lock = threading.Lock()
    project_ids = {owner: 100 + index for index, owner in enumerate(ACCOUNTS)}

    class Vikunja(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def _answer(self, value, status=200):
            data = json.dumps(value).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def _record(self, method, body=None):
            with lock:
                requests.append((method, self.path, self.headers.get("Authorization"), body))

        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            self._record("POST", body)
            if self.path == "/api/v1/login":
                owner = body["username"]
                with lock:
                    attempt = login_counts[owner]
                    login_counts[owner] += 1
                statuses = (login_responses or {}).get(owner, (200,))
                status = statuses[min(attempt, len(statuses) - 1)]
                self._answer({"token": f"token-{owner}"}, status)
                return
            self._answer({})

        def do_GET(self):
            self._record("GET")
            if self.path == "/api/v1/projects?page=1":
                owner = self.headers.get("Authorization", "").removeprefix("Bearer token-")
                self._answer([{
                    "id": project_ids[owner],
                    "title": f"Project {owner}",
                    "owner": {"username": owner},
                }])
                return
            if self.path.startswith("/api/v1/projects/") and self.path.endswith("/users"):
                self._answer([])
                return
            if self.path == "/api/v1/tokens":
                self._answer([])
                return
            self._answer([])

    server = ThreadingHTTPServer(("127.0.0.1", 0), Vikunja)
    server_thread = threading.Thread(target=server.serve_forever, daemon=True)
    server_thread.start()
    base_vars = {
        "ansible_python_interpreter": "auto_silent",
        "vikunja_port": server.server_port,
        "vikunja_api_timeout": 3,
        "vikunja_login_retries": 2,
        "vikunja_login_retry_delay": 0,
        "vikunja_project_share_owner_password_map": PASSWORDS,
        "vikunja_agent_passwords": PASSWORDS,
        "vikunja_token_publish_openbao": False,
        "vikunja_url_openbao_key": "url",
        "vikunja_mcp_url": f"http://127.0.0.1:{server.server_port}/api/v1",
        "vikunja_token_openbao_mount": "secret",
        "vikunja_token_openbao_path": "vikunja",
    }
    play_tasks = []
    if sessions is not None:
        play_tasks.append({
            "ansible.builtin.set_fact": {"vikunja_sessions": sessions},
            "no_log": True,
        })
    play_tasks.extend(tasks)
    playbook = tmp_path / "sessions.yml"
    playbook.write_text(yaml.safe_dump([{
        "hosts": "localhost",
        "connection": "local",
        "gather_facts": False,
        "vars": base_vars,
        "tasks": play_tasks,
    }]), encoding="utf-8")
    env = {
        **os.environ,
        "ANSIBLE_ROLES_PATH": str(ROOT / "roles"),
        "ANSIBLE_LOCAL_TEMP": str(tmp_path / "ansible-tmp"),
    }
    try:
        run = subprocess.run(
            [shutil.which("ansible-playbook"), "-i", "localhost,", str(playbook)],
            cwd=tmp_path,
            capture_output=True,
            text=True,
            timeout=120,
            check=False,
            env=env,
        )
    finally:
        server.shutdown()
        server.server_close()
        server_thread.join(timeout=5)
    return run, requests, login_counts


def test_cached_session_is_never_logged_and_keeps_the_catalog_tags():
    cache = yaml.safe_load((TASKS / "session.yml").read_text(encoding="utf-8"))[1]
    assert cache["no_log"] is True
    catalog = yaml.safe_load((TASKS / "agent_catalog_owner.yml").read_text(encoding="utf-8"))[0]
    assert catalog["ansible.builtin.include_tasks"]["apply"]["tags"] == [
        "vikunja_agent_access",
        "vikunja_declared_projects",
    ]


def test_share_then_token_validation_reuses_one_account_session(tmp_path):
    run, requests, login_counts = _run(tmp_path, [_share("first"), _token("first")])

    assert run.returncode == 0, run.stdout + run.stderr
    assert login_counts == {"first": 1}
    assert any(request[1] == "/api/v1/projects/100/users" and request[2] == "Bearer token-first"
               for request in requests)
    assert any(request[1] == "/api/v1/tokens" and request[2] == "Bearer token-first"
               for request in requests)


def test_each_account_uses_its_own_session_for_share_requests(tmp_path):
    run, requests, login_counts = _run(tmp_path, [_share(owner) for owner in ACCOUNTS])

    assert run.returncode == 0, run.stdout + run.stderr
    assert login_counts == {owner: 1 for owner in ACCOUNTS}
    for index, owner in enumerate(ACCOUNTS):
        assert ("GET", f"/api/v1/projects/{100 + index}/users", f"Bearer token-{owner}", None) in requests


def test_session_older_than_240_seconds_is_replaced(tmp_path):
    old_sessions = {
        "first": {"token": "old-token", "signed_in_at": "2000-01-01 00:00:00"}
    }
    run, requests, login_counts = _run(tmp_path, [_share("first")], sessions=old_sessions)

    assert run.returncode == 0, run.stdout + run.stderr
    assert login_counts == {"first": 1}
    assert any(request[1] == "/api/v1/projects/100/users" and request[2] == "Bearer token-first"
               for request in requests)
    assert all(request[2] != "Bearer old-token" for request in requests)


def test_session_retries_429_and_then_succeeds(tmp_path):
    run, requests, login_counts = _run(
        tmp_path,
        [_share("first")],
        login_responses={"first": (429, 200)},
    )

    assert run.returncode == 0, run.stdout + run.stderr
    assert login_counts == {"first": 2}
    assert any(request[1] == "/api/v1/projects/100/users" and request[2] == "Bearer token-first"
               for request in requests)
