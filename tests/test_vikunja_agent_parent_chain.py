"""Regression checks for the app-agent project's parent allowlist."""

import yaml

from app_agent_helpers import ROOT, _render


RECONCILE = ROOT / "roles/vikunja/tasks/agent_tier_reconcile.yml"


def test_one_assert_requires_each_allowlisted_parent_to_be_allowlisted():
    tasks = yaml.safe_load(RECONCILE.read_text(encoding="utf-8"))
    guard = next(task for task in tasks if task.get("name") == "Require every allowlisted project's parent to be allowlisted")
    assertion = guard["ansible.builtin.assert"]

    assert len(assertion["that"]) == 1
    assert "parent_project_id" in assertion["that"][0]
    assert "vikunja_agent_allowed_project_ids" in assertion["that"][0]
    assert assertion["quiet"] is True

    expression = "{{ " + assertion["that"][0] + " }}"
    assert _render(
        expression,
        {
            "vikunja_agent_allowed_projects": [
                {"id": 1, "parent_project_id": 0},
                {"id": 2, "parent_project_id": 1},
            ],
            "vikunja_agent_allowed_project_ids": [1, 2],
        },
    ) is True
    assert _render(
        expression,
        {
            "vikunja_agent_allowed_projects": [{"id": 2, "parent_project_id": 9}],
            "vikunja_agent_allowed_project_ids": [2],
        },
    ) is False
