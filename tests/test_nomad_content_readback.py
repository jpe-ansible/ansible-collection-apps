"""Run NOMAD's HTTP tasks against a stand-in with the real response shapes."""

import json
import os
import re
import shutil
import subprocess
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
TASKS = ROOT / "roles" / "nomad" / "tasks"

DESIRED = {
    "contentAutoUpdate.enabled": "true",
    "contentAutoUpdate.windowStart": "02:00",
    "contentAutoUpdate.windowEnd": "05:00",
    "contentAutoUpdate.maxBytesPerWindow": "0",
}

IFIXIT = {
    "name": "ifixit_en_all",
    "query": "iFixit",
    "language": "eng",
}
IFIXIT_ENTRY = {
    "id": "14f3e1a5-b58a-4f40-9c18-e9b4c62cbe92",
    "title": "iFixit",
    "size_bytes": 3380000000,
    "download_url": "https://download.kiwix.org/zim/other/ifixit_en_all_2025-12.zim",
    "file_name": "ifixit_en_all_2025-12.zim",
}
STACK_OVERFLOW = {
    "name": "stackoverflow.com_en_all",
    "query": "Stack Overflow",
    "language": "eng",
}
STACK_OVERFLOW_ENTRY = {
    "id": "a88d2f25-5a7f-44d9-9d31-78be843f2481",
    "title": "Stack Overflow",
    "size_bytes": 12000000000,
    "download_url": "https://download.kiwix.org/zim/stackoverflow.com_en_all_2025-12.zim",
    "file_name": "stackoverflow.com_en_all_2025-12.zim",
}
STACK_OVERFLOW_DECOY = {
    **STACK_OVERFLOW_ENTRY,
    "id": "1fd5b5f7-4e4d-4d83-9fd8-a2b1c7d39070",
    "download_url": "https://download.kiwix.org/zim/stackoverflowXcom_en_all_2025-12.zim",
    "file_name": "stackoverflowXcom_en_all_2025-12.zim",
}
CATALOGUE = [IFIXIT_ENTRY, STACK_OVERFLOW_DECOY, STACK_OVERFLOW_ENTRY]


class Nomad(BaseHTTPRequestHandler):
    """A NOMAD admin server: settings, title search, held files and jobs."""

    held = []
    running = []
    apps = []
    install_answer = (200, "")
    keeps_writes = True

    def log_message(self, *_):
        pass

    def _answer(self, value, status=200):
        data = json.dumps(value).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        url = urlparse(self.path)
        query = parse_qs(url.query)
        if url.path == "/api/system/settings":
            key = query["key"][0]
            self._answer({"key": key, "value": self.store.get(key)})
        elif url.path == "/api/zim/list":
            self._answer({"files": [{"name": name} for name in self.held]})
        elif url.path == "/api/system/services":
            self._answer([{"service_name": name, "installed": True} for name in self.apps])
        elif url.path == "/api/downloads/jobs/zim":
            self._answer(self.running)
        elif url.path == "/api/zim/list-remote":
            if query.get("count") != ["100"]:
                self._answer({"error": "count must be 100"}, 422)
                return
            wanted = query.get("query", [""])[0].casefold()
            items = [entry for entry in CATALOGUE if wanted in entry["title"].casefold()]
            self._answer({"items": items})
        else:
            self._answer({"error": "unknown"}, 404)

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if urlparse(self.path).path == "/api/zim/download-remote":
            self.requests.append(("download", body["url"]))
            self._answer({"message": "Download started successfully"})
        elif urlparse(self.path).path == "/api/system/services/install":
            self.requests.append(("install", body["service_name"]))
            status, message = self.install_answer
            self._answer({"success": status == 200, "message": message}, status)
        else:
            self._answer({"error": "unknown"}, 404)

    def do_PATCH(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.requests.append(("patch", body["key"], body["value"]))
        if self.keeps_writes:
            self.store[body["key"]] = str(body["value"])
        self._answer({"success": True})


def _run(tmp_path, tasks, store=None, keeps_writes=True, held=(), running=(), archives=None,
         cap=0, check=False):
    Nomad.store = dict(store or {})
    Nomad.keeps_writes = keeps_writes
    Nomad.held = list(held)
    Nomad.running = list(running)
    Nomad.requests = []

    server = ThreadingHTTPServer(("127.0.0.1", 0), Nomad)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        playbook = tmp_path / "play.yml"
        playbook.write_text(yaml.safe_dump([{
            "hosts": "localhost",
            "connection": "local",
            "gather_facts": False,
            "vars": {
                "nomad_url": f"http://127.0.0.1:{server.server_port}",
                "nomad_api_timeout": 5,
                "nomad_content_auto_update": True,
                "nomad_content_window_start": "02:00",
                "nomad_content_window_end": "05:00",
                "nomad_content_max_bytes_per_window": cap,
                "nomad_archives": archives if archives is not None else [IFIXIT],
            },
            "tasks": [{"ansible.builtin.include_tasks": str(TASKS / name)} for name in tasks],
        }]), encoding="utf-8")
        command = [shutil.which("ansible-playbook"), "-i", "localhost,"]
        if check:
            command.append("--check")
        return subprocess.run(
            command + [str(playbook)],
            cwd=tmp_path, capture_output=True, text=True, timeout=180, check=False,
            env={**os.environ, "ANSIBLE_LOCAL_TEMP": str(tmp_path / "ansible-tmp")},
        )
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


def _changed(run) -> int:
    match = re.search(r"changed=(\d+)", run.stdout)
    assert match, run.stdout
    return int(match.group(1))


SETTINGS_TASKS = ("content_settings.yml",)
ARCHIVE_TASKS = ("archives.yml",)


def test_a_second_run_changes_nothing(tmp_path):
    first = _run(tmp_path, SETTINGS_TASKS)
    assert first.returncode == 0, first.stdout + first.stderr
    assert sorted(request[1] for request in Nomad.requests) == sorted(DESIRED)
    assert _changed(first) > 0

    second = _run(tmp_path, SETTINGS_TASKS, store=Nomad.store)
    assert second.returncode == 0, second.stdout + second.stderr
    assert Nomad.requests == []
    assert _changed(second) == 0


def test_read_back_failure_stops_the_run(tmp_path):
    run = _run(
        tmp_path,
        SETTINGS_TASKS,
        store={"contentAutoUpdate.enabled": "false"},
        keeps_writes=False,
    )
    assert run.returncode != 0
    assert "did not keep what it was asked" in run.stdout + run.stderr


def test_boolean_settings_compare_as_lowercase_strings(tmp_path):
    run = _run(
        tmp_path,
        SETTINGS_TASKS,
        store={**DESIRED, "contentAutoUpdate.enabled": True},
    )
    assert run.returncode == 0, run.stdout + run.stderr
    assert Nomad.requests == []


@pytest.mark.parametrize(
    ("archive", "entry"),
    [(IFIXIT, IFIXIT_ENTRY), (STACK_OVERFLOW, STACK_OVERFLOW_ENTRY)],
)
def test_missing_archive_is_fetched_from_title_search_by_file_name(tmp_path, archive, entry):
    run = _run(tmp_path, ARCHIVE_TASKS, archives=[archive])
    assert run.returncode == 0, run.stdout + run.stderr
    assert Nomad.requests == [("download", entry["download_url"])]


@pytest.mark.parametrize(
    ("held", "running"),
    [
        ([IFIXIT_ENTRY["file_name"]], []),
        *[
            ([], [{"status": status, "url": IFIXIT_ENTRY["download_url"]}])
            for status in ("waiting", "active", "delayed")
        ],
    ],
)
def test_held_and_in_flight_archives_are_left_alone(tmp_path, held, running):
    run = _run(tmp_path, ARCHIVE_TASKS, held=held, running=running)
    assert run.returncode == 0, run.stdout + run.stderr
    assert Nomad.requests == []


def test_unknown_archive_name_fails(tmp_path):
    run = _run(
        tmp_path,
        ARCHIVE_TASKS,
        archives=[{"name": "no_such_archive_en_all", "query": "Nothing", "language": "eng"}],
    )
    assert run.returncode != 0
    assert "no_such_archive_en_all" in run.stdout + run.stderr


@pytest.mark.parametrize(
    ("cap", "should_fail"),
    [(1000, True), (IFIXIT_ENTRY["size_bytes"] + 1, False)],
)
def test_per_window_cap_must_fit_the_biggest_archive(tmp_path, cap, should_fail):
    run = _run(tmp_path, ARCHIVE_TASKS, cap=cap)
    if should_fail:
        assert run.returncode != 0
        assert "would never be updated" in run.stdout + run.stderr
    else:
        assert run.returncode == 0, run.stdout + run.stderr
        assert Nomad.requests == [("download", IFIXIT_ENTRY["download_url"])]


def test_dry_run_writes_nothing_and_reports_planned_changes(tmp_path):
    run = _run(tmp_path, SETTINGS_TASKS + ARCHIVE_TASKS, check=True)
    assert run.returncode == 0, run.stdout + run.stderr
    assert Nomad.requests == []
    assert _changed(run) > 0
    assert "would be set to" in run.stdout
    assert "would be fetched" in run.stdout


@pytest.mark.parametrize(
    ("apps", "answer", "asked", "changed", "ok"),
    [
        ([], (200, "Service nomad_kiwix_server installation initiated"), True, 1, True),
        (["nomad_kiwix_server"], (200, ""), False, 0, True),
        ([], (400, "Service nomad_kiwix_server installation is already in progress"), True, 0, True),
        ([], (400, "Service nomad_kiwix_server not found"), True, 0, False),
    ],
    ids=["missing", "installed", "installing", "refused"],
)
def test_the_library_app_is_installed_once(tmp_path, monkeypatch, apps, answer, asked, changed, ok):
    monkeypatch.setattr(Nomad, "apps", apps)
    monkeypatch.setattr(Nomad, "install_answer", answer)
    run = _run(tmp_path, ("library_app.yml",))
    assert (run.returncode == 0) is ok, run.stdout + run.stderr
    assert Nomad.requests == ([("install", "nomad_kiwix_server")] if asked else [])
    # The include itself never counts as a change.
    assert _changed(run) == changed
