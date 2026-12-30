"""Check-mode contracts for Homarr upgrades."""

import yaml

from health_probes_check_mode_support import REPO, _tasks_in


def test_homarr_build_download_verifies_digest_before_stopping_services():
    relative_path = "roles/homarr/tasks/upgrade.yml"
    tasks = yaml.safe_load((REPO / relative_path).read_text(encoding="utf-8"))
    upgrade = next(task for task in tasks if task.get("name") == "Upgrade Homarr to the pinned release")
    block = upgrade["block"]
    download = next(task for task in block if task.get("name") == "Download the pinned Homarr build")
    stop = next(task for task in block if task.get("name") == "Stop Homarr and redis before replacing the build")

    assert download["ansible.builtin.get_url"]["checksum"] == "sha256:{{ homarr_build_sha256 }}"
    assert block.index(download) < block.index(stop)


def test_homarr_converger_output_consumers_skip_check_mode():
    relative_path = "roles/homarr/tasks/integrations.yml"
    tasks = yaml.safe_load((REPO / relative_path).read_text(encoding="utf-8"))
    task_by_name = {task.get("name"): task for task in _tasks_in(tasks)}

    report = task_by_name["Report what the converger did"]
    assert report.get("when") == "not ansible_check_mode"
    publish = task_by_name["Publish the Homarr API key to OpenBao"]
    assert "not ansible_check_mode" in publish.get("when")
    failure = task_by_name["Surface a converger failure with its reason"]
    assert failure.get("when") == ["not ansible_check_mode", "homarr_api_result.rc != 0"]


def test_recovery_precedes_the_package_install_and_the_long_installer_is_polled():
    tasks = yaml.safe_load((REPO / "roles/homarr/tasks/main.yml").read_text(encoding="utf-8"))
    recovery = next(i for i, task in enumerate(tasks)
                    if task.get("ansible.builtin.import_role", {}).get("name") == "jacobpevans.platform.apt_recovery")
    install = next(i for i, task in enumerate(tasks) if "ansible.builtin.apt" in task)
    installer = next(task for task in tasks
                     if task["name"] == "Install Homarr via the pinned community-scripts installer")
    assert recovery < install
    assert installer["async"] == "{{ homarr_install_timeout }}"
    assert installer["poll"] > 0
