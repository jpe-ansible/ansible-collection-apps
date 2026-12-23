"""Every Hermes bridge identity logs in to Vikunja with a password resolved from
`bao_apps_secrets[<username>_login_password]` (roles/vikunja
hermes_bridge_password_one.yml, `mandatory`). That field only exists at
secret/apps/vikunja when the openbao role generates it, so each declared
identity must be listed in `openbao_generated_app_secrets.vikunja` -- otherwise
the bridge include aborts for every identity.

The check that every declared identity is listed in the openbao role's
generated secrets reads dryvist.secrets_management and stays with the
deploying repository.
"""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
PASSWORD_TASK = ROOT / "roles/vikunja/tasks/hermes_bridge_password_one.yml"


def _vikunja_identities() -> list[str]:
    defaults = {}
    for path in sorted((ROOT / "roles/vikunja/defaults/main").glob("*.yml")):
        defaults.update(yaml.safe_load(path.read_text(encoding="utf-8")) or {})
    return [item["username"] for item in defaults["vikunja_hermes_bridge_identities"]]


def test_the_password_field_name_is_username_login_password():
    # Guards the naming convention the assertion below derives from.
    assert "~ '_login_password'" in PASSWORD_TASK.read_text(encoding="utf-8")


def test_hermes_is_a_declared_bridge_identity():
    # Keeps the identity list these tests read from passing vacuously.
    assert "hermes" in _vikunja_identities()

