"""Service steps skip what a dry run of a first installation has not written."""

import yaml

from health_probes_check_mode_support import _tasks_in, role_file


def _task(tasks, name):
    return next(task for task in _tasks_in(tasks) if task.get("name") == name)


def _conditions(task):
    when = task.get("when", [])
    return when if isinstance(when, list) else [when]


def _role_yaml(role, path):
    return yaml.safe_load(role_file(f"roles/{role}/{path}").read_text(encoding="utf-8"))


def test_nautobot_service_consumers_skip_unwritten_units():
    main = _role_yaml("nautobot", "tasks/main.yml")
    application = _role_yaml("nautobot", "tasks/application_bringup.yml")
    handlers = _role_yaml("nautobot", "handlers/main.yml")
    unit_probes = {
        "Check for the Nautobot server systemd unit": (
            "nautobot_server_unit_file",
            "/etc/systemd/system/nautobot-server.service",
        ),
        "Check for the Nautobot worker systemd unit": (
            "nautobot_worker_unit_file",
            "/etc/systemd/system/nautobot-worker.service",
        ),
        "Check for the Nautobot scheduler systemd unit": (
            "nautobot_scheduler_unit_file",
            "/etc/systemd/system/nautobot-scheduler.service",
        ),
    }
    main_names = [task.get("name") for task in _tasks_in(main)]

    for name, (register, path) in unit_probes.items():
        probe = _task(main, name)
        assert probe["ansible.builtin.stat"]["path"] == path
        assert probe["register"] == register
        assert probe["when"] == "ansible_check_mode"
        assert main_names.index(name) < main_names.index("Converge the server layer through the collection role")

    application_include = _task(main, "Include the Nautobot application bring-up")
    assert application_include["ansible.builtin.include_tasks"]["file"] == "application_bringup.yml"
    service_gate = _conditions(_task(application, "Enable and start the Nautobot services"))[1]
    for unit, register in (
        ("nautobot-server", "nautobot_server_unit_file"),
        ("nautobot-worker", "nautobot_worker_unit_file"),
        ("nautobot-scheduler", "nautobot_scheduler_unit_file"),
    ):
        assert f"item == '{unit}' and {register}.stat.exists" in service_gate
    assert service_gate.startswith("not ansible_check_mode or")

    handler_gate = _conditions(_task(handlers, "Restart nautobot services"))[1]
    for register, _path in unit_probes.values():
        assert f"{register}.stat.exists" in handler_gate


def test_nautobot_redis_service_steps_skip_a_previewed_package():
    tasks = _role_yaml("nautobot", "tasks/system_and_redis.yml")
    handlers = _role_yaml("nautobot", "handlers/main.yml")
    gate = "not (ansible_check_mode and nautobot_system_packages_install is changed)"

    assert _task(tasks, "Install Nautobot system packages")["register"] == "nautobot_system_packages_install"
    assert _task(tasks, "Enable and start Redis")["when"] == gate
    assert _task(handlers, "Restart redis")["when"] == gate


def test_zammad_service_steps_skip_previewed_package_installs():
    packages = _role_yaml("zammad", "tasks/main/packages_and_signing.yml")
    elasticsearch = _role_yaml("zammad", "tasks/main/elasticsearch_and_package.yml")
    nginx = _role_yaml("zammad", "tasks/main/nginx_and_bootstrap.yml")
    handlers = _role_yaml("zammad", "handlers/main.yml")
    system_gate = "not (ansible_check_mode and zammad_system_packages_install is changed)"
    es_gate = "not (ansible_check_mode and zammad_elasticsearch_install is changed)"

    assert _task(packages, "Install Zammad system packages")["register"] == "zammad_system_packages_install"
    assert _task(packages, "Enable and start Redis")["when"] == system_gate
    assert _task(elasticsearch, "Install Elasticsearch")["register"] == "zammad_elasticsearch_install"
    assert _task(elasticsearch, "Enable and start Elasticsearch")["when"] == es_gate
    assert es_gate in _conditions(_task(elasticsearch, "Wait for Elasticsearch to answer"))

    nginx_service_conditions = _conditions(_task(nginx, "Enable and start the Zammad + nginx services"))
    assert system_gate in nginx_service_conditions
    assert "not (ansible_check_mode and not zammad_configured)" in nginx_service_conditions

    assert _task(handlers, "Restart redis")["when"] == system_gate
    assert es_gate in _conditions(_task(handlers, "Restart elasticsearch"))
    assert system_gate in _conditions(_task(handlers, "Reload nginx"))
    assert "not (ansible_check_mode and not zammad_configured)" in _conditions(_task(handlers, "Restart zammad"))


def test_vikunja_service_steps_skip_an_unwritten_unit():
    main = _role_yaml("vikunja", "tasks/main.yml")
    handlers = _role_yaml("vikunja", "handlers/main.yml")
    gate = "not ansible_check_mode or vikunja_unit_file.stat.exists"

    probe = _task(main, "Check for the Vikunja systemd unit")
    assert probe["register"] == "vikunja_unit_file"
    assert probe["ansible.builtin.stat"]["path"] == "/etc/systemd/system/vikunja.service"
    assert "ansible_check_mode" in str(_conditions(probe))
    assert gate in _conditions(_task(main, "Enable and start Vikunja"))
    assert gate in _conditions(_task(handlers, "Restart vikunja"))


def test_mssql_sample_database_execs_handle_check_mode():
    tasks = _role_yaml("mssql_docker", "tasks/restore_samples.yml")
    probe = _task(tasks, "Check if sample databases already exist")
    restore_bak = _task(tasks, "Restore .bak sample databases")
    run_sql = _task(tasks, "Run SQL script databases")
    verify = _task(tasks, "Verify sample databases were restored")

    assert probe["check_mode"] is False
    assert "not ansible_check_mode" in _conditions(restore_bak)
    assert "not ansible_check_mode" in _conditions(run_sql)
    assert verify["check_mode"] is False
    assert all(task["no_log"] is True for task in (probe, restore_bak, run_sql, verify))


def test_mssql_sample_backup_restore_maps_each_logical_file():
    defaults = _role_yaml("mssql_docker", "defaults/main.yml")
    databases = defaults["mssql_docker_sample_databases"]
    logical_files = {
        database["name"]: [(file["name"], file["suffix"]) for file in database["logical_files"]]
        for database in databases
        if database.get("type", "bak") == "bak"
    }

    assert logical_files == {
        "AdventureWorksLT2022": [
            ("AdventureWorksLT2022_Data", ".mdf"),
            ("AdventureWorksLT2022_Log", "_log.ldf"),
        ],
        "AdventureWorks2022": [
            ("AdventureWorks2022_Data", ".mdf"),
            ("AdventureWorks2022_Log", "_log.ldf"),
        ],
        "AdventureWorksDW2022": [
            ("AdventureWorksDW2022_data", ".mdf"),
            ("AdventureWorksDW2022_Log", "_log.ldf"),
        ],
        "WideWorldImporters-Full": [
            ("WWI_Primary", ".mdf"),
            ("WWI_UserData", "_UserData.ndf"),
            ("WWI_Log", "_log.ldf"),
            ("WWI_InMemory_Data_1", "_InMemory_Data_1"),
        ],
    }

    restore = _task(_role_yaml("mssql_docker", "tasks/restore_samples.yml"), "Restore .bak sample databases")
    query = restore["community.docker.docker_container_exec"]["argv"][-1]
    assert "{% for file in item.logical_files %}" in query
    assert "{{ item.name }}{{ file.suffix }}" in query
