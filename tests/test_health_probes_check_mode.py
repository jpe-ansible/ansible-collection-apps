"""Read-only health probes that must execute in Ansible check mode."""

import pytest
import yaml

from health_probes_check_mode_support import _tasks_in, role_file

PROBES = (
    ("roles/homarr/tasks/main.yml", "Verify Homarr answers over HTTP"),
    ("roles/immich/tasks/main.yml", "Verify the Immich component responds"),
    ("roles/immich/tasks/main.yml", "Verify Valkey reports healthy"),
    ("roles/mailpit_docker/tasks/main.yml", "Verify Mailpit web UI health"),
    ("roles/mssql_docker/tasks/main.yml", "Verify SQL Server is accepting connections"),
    ("roles/n8n_docker/tasks/main.yml", "Verify n8n /healthz endpoint"),
    ("roles/n8n_docker/tasks/main.yml", "Read n8n frontend settings (owner-setup state)"),
    (
        "roles/nautobot/tasks/application_bringup.yml",
        "Wait for the Nautobot web UI to answer",
    ),
    ("roles/vikunja/tasks/main.yml", "Wait for Vikunja to answer its info endpoint"),
    ("roles/zammad/tasks/main/search_and_health.yml", "Wait for the Zammad web UI to answer through nginx"),
    ("roles/zammad/tasks/main/search_and_health.yml", "Wait for the Zammad web UI to answer after the restart"),
    ("roles/zammad/tasks/main/elasticsearch_and_package.yml", "Wait for Elasticsearch to answer"),
)

FIRST_INSTALL_GUARDS = {
    ("roles/homarr/tasks/main.yml", "Verify Homarr answers over HTTP"): "homarr_installer",
    ("roles/immich/tasks/main.yml", "Verify the Immich component responds"): "immich_compose",
    ("roles/immich/tasks/main.yml", "Verify Valkey reports healthy"): "immich_compose",
    ("roles/mailpit_docker/tasks/main.yml", "Verify Mailpit web UI health"): "mailpit_docker_compose",
    ("roles/nautobot/tasks/application_bringup.yml", "Wait for the Nautobot web UI to answer"): "nautobot_server_binary",
    ("roles/vikunja/tasks/main.yml", "Wait for Vikunja to answer its info endpoint"): "vikunja_service",
    ("roles/zammad/tasks/main/search_and_health.yml", "Wait for the Zammad web UI to answer through nginx"): "zammad_searchindex_marker",
    ("roles/zammad/tasks/main/search_and_health.yml", "Wait for the Zammad web UI to answer after the restart"): "zammad_searchindex_marker",
    ("roles/zammad/tasks/main/elasticsearch_and_package.yml", "Wait for Elasticsearch to answer"): "zammad_es_service",
}

REGISTERED_RESULTS = (
    ("roles/homarr/tasks/main.yml", "Install Homarr via the pinned community-scripts installer", "homarr_installer"),
    ("roles/immich/tasks/main.yml", "Deploy the Immich component via docker compose", "immich_compose"),
    ("roles/mailpit_docker/tasks/main.yml", "Deploy Mailpit via docker compose", "mailpit_docker_compose"),
    (
        "roles/nautobot/tasks/application_bringup.yml",
        "Read whether the Nautobot server binary exists",
        "nautobot_server_binary",
    ),
    ("roles/vikunja/tasks/main.yml", "Enable and start Vikunja", "vikunja_service"),
    ("roles/zammad/tasks/main/elasticsearch_and_package.yml", "Enable and start Elasticsearch", "zammad_es_service"),
)


@pytest.mark.parametrize(("relative_path", "task_name"), PROBES)
def test_read_only_health_probes_run_in_check_mode(relative_path, task_name):
    tasks = yaml.safe_load(role_file(relative_path).read_text(encoding="utf-8"))
    task = next((task for task in _tasks_in(tasks) if task.get("name") == task_name), None)

    assert task is not None, f"Task not found: {task_name}"
    assert task.get("check_mode") is False
    assert task.get("changed_when") is False
    if (
        relative_path == "roles/grafana_stack/tasks/verify.yml"
        and task_name != "Capture stack diagnostics on failure"
    ):
        when = task.get("when", "")
        condition = " ".join(when) if isinstance(when, list) else when
        assert "not ansible_check_mode" in condition
        assert "grafana_stack_compose" in condition
    if (
        relative_path == "roles/proxmox_backup_server/tasks/main.yml"
        and task_name == "Re-read the datastores after creation"
    ):
        when = task.get("when", "")
        condition = " ".join(when) if isinstance(when, list) else when
        assert "not ansible_check_mode" in condition
        assert "proxmox_backup_server_datastore_list" in condition
    guard = FIRST_INSTALL_GUARDS.get((relative_path, task_name))
    if guard:
        when = task.get("when", "")
        condition = " ".join(when) if isinstance(when, list) else when
        assert "not ansible_check_mode" in condition
        assert guard in condition


@pytest.mark.parametrize(("relative_path", "task_name", "register_name"), REGISTERED_RESULTS)
def test_first_install_probe_guards_use_registered_results(relative_path, task_name, register_name):
    tasks = yaml.safe_load(role_file(relative_path).read_text(encoding="utf-8"))
    task = next((task for task in _tasks_in(tasks) if task.get("name") == task_name), None)

    assert task is not None, f"Task not found: {task_name}"
    assert task.get("register") == register_name
