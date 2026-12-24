"""The identities the bridge derives from `vikunja_guest_agent_projects`: one per
agent that has a guest of its own, ordered by agent name, reaching only its own
project and publishing to its own OpenBao path.

These render the REAL expression out of the role defaults.
"""

from vikunja_hermes_task_support import INTAKE, defaults, render_template


def _identities(guest_projects: dict) -> list[dict]:
    declared = defaults()
    return render_template(
        declared["vikunja_hermes_bridge_identities"],
        {
            "vikunja_hermes_bridge_shared_identities": declared[
                "vikunja_hermes_bridge_shared_identities"
            ],
            "vikunja_guest_agent_projects": guest_projects,
            "vikunja_hermes_intake_permissions": INTAKE,
        },
    )


def test_without_a_guest_agent_only_the_shared_identities_are_declared():
    assert [item["username"] for item in _identities({})] == ["donna", "hermes"]


def test_a_guest_agent_is_declared_for_its_own_project_and_path():
    identities = _identities({"demo-agent": 7})
    assert len(identities) == 3
    assert identities[2] == {
        "username": "demo_agent",
        "project_shares": [
            {"project_id": 7, "owner_username": "svc-mcp-rw", "permission": 1}
        ],
        "token_permissions": INTAKE,
        "openbao_mount": "secret",
        "openbao_path": "ai/demo-agent",
        "kv_field": "DEMO_AGENT_VIKUNJA_API_TOKEN",
    }
