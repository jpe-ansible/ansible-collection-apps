"""The YouTrack agent accounts use the synced role without delete permissions."""
from app_agent_helpers import _render, _yaml


DELETE_PERMISSION_KEYS = [
    "JetBrains.YouTrack.DELETE_ISSUE",
    "JetBrains.YouTrack.DELETE_COMMENT",
    "JetBrains.YouTrack.DELETE_ATTACHMENT_ISSUE",
    "JetBrains.YouTrack.CREATE_ATTACHMENT_ISSUE",
    "JetBrains.YouTrack.CREATE_ARTICLE_COMMENT",
    "JetBrains.YouTrack.CREATE_ARTICLE",
]

# The deploying repository's YouTrack play supplies these two variables to the
# role. They are fixed here, copied from that play, so this collection's copy of
# the test needs no playbook.
DEPLOYED_YOUTRACK_AGENT_HUB_ROLES = [
    {
        "name": "Agent Writer",
        "copy_from": "Contributor",
        "deny": [
            "JetBrains.YouTrack.DELETE_ISSUE",
            "JetBrains.YouTrack.DELETE_COMMENT",
            "JetBrains.YouTrack.DELETE_ATTACHMENT_ISSUE",
            # Uploaders and article commenters can delete their own files and comments, so agents get neither.
            "JetBrains.YouTrack.CREATE_ATTACHMENT_ISSUE",
            "JetBrains.YouTrack.CREATE_ARTICLE_COMMENT",
            "JetBrains.YouTrack.CREATE_ARTICLE",
        ],
    }
]
DEPLOYED_YOUTRACK_AGENT_CLERK_ROLES = [{"role": "Agent Writer"}]


def test_agent_accounts_use_only_agent_writer_without_delete_permissions():
    defaults = _yaml("roles/youtrack/defaults/main.yml")
    expected_role = {
        "name": "Agent Writer",
        "copy_from": "Contributor",
        "deny": DELETE_PERMISSION_KEYS,
    }

    assert DEPLOYED_YOUTRACK_AGENT_HUB_ROLES == [expected_role]
    assert DEPLOYED_YOUTRACK_AGENT_CLERK_ROLES == [{"role": "Agent Writer"}]
    assert expected_role["deny"] == DELETE_PERMISSION_KEYS

    accounts = defaults["youtrack_agent_accounts"]
    assert len(accounts) == 3
    shared = accounts[0]
    assert shared["login"] == "{{ youtrack_agent_write_login }}"
    assert shared["roles"] == [{"role": "Agent Writer"}]
    assert shared["ensure_user"] is True
    assert shared["exclusive"] is True

    for account in accounts:
        roles = account.get("roles", [])
        if isinstance(roles, str):
            roles = _render(
                roles,
                {"youtrack_agent_clerk_roles": DEPLOYED_YOUTRACK_AGENT_CLERK_ROLES},
            )
        assert all(role["role"] == "Agent Writer" for role in roles)

    clerk = accounts[1]
    assert clerk["roles"] == "{{ youtrack_agent_clerk_roles }}"
    assert clerk["exclusive"] is True
    assert clerk["teams"] == "{{ youtrack_agent_clerk_teams }}"

    eval_account = accounts[2]
    assert eval_account["exclusive"] is True
    assert eval_account["roles"] == [
        {"role": "Agent Writer", "project": "EVAL"},
        {"role": "Agent Writer", "project": "TEST"},
    ]

    publisher = _yaml("roles/youtrack/tasks/publish_agent_token.yml")
    ensure_users = next(
        task for task in publisher if task["name"] == "Ensure Hub users for YouTrack agent accounts marked for creation"
    )
    declared = ensure_users["vars"]["service_users_declared"][0]
    assert declared["roles"] == "{{ youtrack_agent_account.roles }}"
    assert declared["exclusive"] == (
        "{{ youtrack_agent_account.exclusive | default(false) | bool }}"
    )
