# Run from the repository root with: python3 -m pytest tests --ignore=tests/e2e -v
"""Contract for the declared list of Vikunja projects."""

from app_agent_helpers import ROOT, _render, _task_tree, _uri_tasks, _vikunja_defaults, _yaml

PATH = ROOT / "roles/vikunja/tasks/declared_projects.yml"
OWNER = "svc-owner"


def _project(project_id, title, **fields):
    return {"id": project_id, "title": title, "owner": {"username": OWNER}} | fields


CATALOG = [
    _project(1, "Old", parent_project_id=0),
    _project(2, "Nested", parent_project_id=1),
    _project(4, "No parent"),
    _project(5, "Foreign", parent_project_id=0) | {"owner": {"username": "admin"}},
]


def _call(method):
    calls = [t for t in _uri_tasks(PATH) if t["ansible.builtin.uri"]["method"] == method]
    assert len(calls) == 1
    return calls[0]


def _runs(task, entry):
    """Render the task's when for one entry against CATALOG."""
    block_vars = _yaml(str(PATH))[0]["vars"]
    variables = {
        "vikunja_agent_project_catalog": CATALOG,
        "vikunja_declared_projects_owner_username": OWNER,
        "vikunja_declared_project": entry,
    }
    variables["vikunja_declared_projects_owned"] = _render(
        block_vars["vikunja_declared_projects_owned"], variables
    )
    return _render("{{ " + task["when"] + " }}", variables)


def test_the_default_list_is_empty_and_skips_the_include():
    include = next(
        task
        for task in _task_tree(_yaml("roles/vikunja/tasks/main.yml"))
        if isinstance(task.get("ansible.builtin.include_tasks"), dict)
        and task["ansible.builtin.include_tasks"]["file"] == "declared_projects.yml"
    )

    def included(entries):
        variables = {"ansible_check_mode": False, "vikunja_declared_projects": entries}
        return all(_render("{{ " + clause + " }}", variables) for clause in include["when"])

    default = _vikunja_defaults()["vikunja_declared_projects"]
    assert default == []
    assert not included(default)
    assert included([{"title": "New"}])


def test_no_call_deletes_archives_or_moves_a_project():
    assert {t["ansible.builtin.uri"]["method"] for t in _uri_tasks(PATH)} == {"GET", "POST", "PUT"}
    assert "is_archived" not in PATH.read_text(encoding="utf-8")
    assert "parent_project_id" not in str(_call("POST")["ansible.builtin.uri"]["body"])


def test_the_rename_sends_the_complete_record_with_only_the_title_changed():
    record = _project(2, "Nested", parent_project_id=1, description="Keep", is_archived=False)
    body = _render(
        _call("POST")["ansible.builtin.uri"]["body"],
        {
            "vikunja_declared_read": {
                "json": record,
                "vikunja_declared_project": {"id": 2, "title": "New", "parent_project_id": 9},
            }
        },
    )
    assert body == record | {"title": "New"}


def test_a_title_that_is_already_right_causes_no_write():
    read = _call("GET")
    assert _runs(read, {"id": 1, "title": "Old"}) is False
    assert _runs(read, {"id": 1, "title": "New"}) is True
    results = [{"skipped": True}, {"json": {"id": 1}}]
    loop = _render(
        _call("POST")["loop"], {"vikunja_declared_projects_read": {"results": results}}
    )
    assert loop == results[1:]


def test_only_a_title_missing_under_its_parent_is_created_there():
    create = _call("PUT")
    assert _runs(create, {"title": "Nested", "parent_project_id": 1}) is False
    assert _runs(create, {"title": "No parent"}) is False
    assert _runs(create, {"title": "Foreign"}) is True
    entry = {"title": "Nested", "parent_project_id": 4}
    assert _runs(create, entry) is True
    body = create["ansible.builtin.uri"]["body"]
    assert {
        key: _render(value, {"vikunja_declared_project": entry}) for key, value in body.items()
    } == entry


def test_every_assert_stands_before_the_first_write():
    tasks = list(_task_tree(_yaml(str(PATH))))
    asserts = [i for i, task in enumerate(tasks) if "ansible.builtin.assert" in task]
    writes = [
        i
        for i, task in enumerate(tasks)
        if task.get("ansible.builtin.uri", {}).get("method") in ("POST", "PUT")
    ]
    assert len(asserts) == 4
    assert max(asserts) < min(writes)
    untitled = next(
        task["vars"]["vikunja_declared_projects_untitled"]
        for task in tasks
        if "vikunja_declared_projects_untitled" in task.get("vars", {})
    )
    faulty = [{"id": 1}, {"title": 5}, {"title": " "}]
    entries = [*faulty, {"title": "Valid"}]
    assert _render(untitled, {"vikunja_declared_projects": entries}) == faulty
