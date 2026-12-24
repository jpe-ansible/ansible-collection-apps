"""Every Hermes bridge identity logs in to Vikunja with a password resolved from
`bao_apps_secrets[<username>_login_password]` (roles/vikunja
hermes_bridge_password_one.yml, `mandatory`). That field only exists at
secret/apps/vikunja when the openbao role generates it, so each declared
identity must be listed in `openbao_generated_app_secrets.vikunja` -- otherwise
the bridge include aborts for every identity.
"""

from pathlib import Path

import yaml
from ansible.parsing.dataloader import DataLoader
from ansible.template import Templar, trust_as_template

ROOT = Path(__file__).resolve().parents[1]
PASSWORD_TASK = ROOT / "roles/vikunja/tasks/hermes_bridge_password_one.yml"


def _vikunja_identities() -> list[str]:
    defaults = {}
    for path in sorted((ROOT / "roles/vikunja/defaults/main").glob("*.yml")):
        defaults.update(yaml.safe_load(path.read_text(encoding="utf-8")) or {})
    # The list is a Jinja expression in the defaults, so it has to be rendered
    # before its identities can be read.
    templar = Templar(loader=DataLoader())
    templar.available_variables = {
        "vikunja_hermes_bridge_shared_identities": defaults["vikunja_hermes_bridge_shared_identities"],
        "vikunja_guest_agent_projects": defaults["vikunja_guest_agent_projects"],
        "vikunja_hermes_intake_permissions": defaults["vikunja_hermes_intake_permissions"],
    }
    rendered = templar.template(trust_as_template(defaults["vikunja_hermes_bridge_identities"]))
    return [item["username"] for item in rendered]


def _generated_vikunja_fields() -> list[str]:
    # Fixture: openbao_generated_app_secrets.vikunja from the openbao role in
    # dryvist.secrets_management (v0.228.0). The catalog stays in that
    # collection; the assertion stays on this role's identities. The openbao
    # role also generates <name>_login_password for every agent with a guest of
    # its own, so an entry of vikunja_guest_agent_projects needs no addition to
    # this fixed list.
    return [
        "donna_login_password",
        "hermes_login_password",
        "ai_jobs_login_password",
        "openhands_login_password",
        "svc_mcp_clerk_password",
    ]


def test_the_password_field_name_is_username_login_password():
    # Guards the naming convention the assertion below derives from.
    assert "~ '_login_password'" in PASSWORD_TASK.read_text(encoding="utf-8")


def test_hermes_is_a_declared_bridge_identity():
    # Keeps the contract below from passing vacuously.
    assert "hermes" in _vikunja_identities()


def test_every_bridge_identity_has_a_generated_login_password():
    generated = _generated_vikunja_fields()
    missing = [
        f"{username}_login_password"
        for username in _vikunja_identities()
        if f"{username}_login_password" not in generated
    ]
    assert not missing, f"not generated at secret/apps/vikunja: {missing}"
