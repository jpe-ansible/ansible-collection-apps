"""Regression tests for Homarr credentials login session detection."""

import io
import json
import sys
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
FILES = ROOT / "roles/homarr/files"
if str(FILES) not in sys.path:
    sys.path.insert(0, str(FILES))

import homarr_api  # noqa: E402
from homarr_trpc import Homarr  # noqa: E402


def _api_with_session(session_status, session_body):
    api = Homarr("http://homarr.example.test")
    responses = iter(
        [
            (200, '{"csrfToken":"csrf"}'),
            (302, ""),
            (session_status, session_body),
        ]
    )
    api._open = lambda _request: next(responses)
    return api


def test_login_accepts_v2_allowlisted_session_user_id():
    api = _api_with_session(200, json.dumps({"user": {"id": "admin-id"}}))

    assert api.login("admin", "password") is True


def test_login_still_accepts_legacy_top_level_user_id():
    api = _api_with_session(200, json.dumps({"userId": "admin-id"}))

    assert api.login("admin", "password") is True


def test_login_rejects_session_without_user_identity():
    api = _api_with_session(200, json.dumps({"user": {"name": "admin"}}))

    assert api.login("admin", "password") is False


def test_login_rejects_non_successful_session_response():
    api = _api_with_session(401, json.dumps({"user": {"id": "admin-id"}}))

    assert api.login("admin", "password") is False


def test_new_password_reaches_homarr_while_the_api_key_still_works(monkeypatch):
    resets = []

    class RefusedLogin:
        def __init__(self, _api_base):
            pass

        def trpc(self, *_args, **_kwargs):
            return []

        def login(self, _username, _password):
            return False

    spec = {
        "api_base": "http://homarr.example.test",
        "api_key": "working-key",
        "admin_username": "Admin",
        "admin_password": "new-password",
        "db_path": "db",
        "bcrypt_module": "bcrypt",
    }
    monkeypatch.setattr(homarr_api, "Homarr", RefusedLogin)
    monkeypatch.setattr(homarr_api, "reset_admin_password", lambda *args: resets.append(args))
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(spec)))

    with pytest.raises(homarr_api.HomarrError, match="after resetting"):
        homarr_api.main()
    assert resets == [("db", "bcrypt", "admin", "new-password")]
