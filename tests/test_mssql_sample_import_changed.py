from __future__ import annotations

import functools
import json
import os
import shutil
import subprocess
import sys
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

import yaml

from app_agent_helpers import ROOT


def test_sql_sample_import_reports_a_change_from_the_real_restore_tasks(tmp_path):
    ansible_playbook = shutil.which("ansible-playbook")
    assert ansible_playbook is not None

    sample = tmp_path / "Northwind.sql"
    sample.write_text("SELECT 1;\n", encoding="utf-8")

    class _QuietHandler(SimpleHTTPRequestHandler):
        def log_message(self, _format, *_args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(_QuietHandler, directory=str(tmp_path)))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        collections = tmp_path / "collections"
        module_path = collections / "ansible_collections/community/docker/plugins/modules/docker_container_exec.py"
        module_path.parent.mkdir(parents=True)
        module_path.write_text(
            """#!/usr/bin/python3
from ansible.module_utils.basic import AnsibleModule

module = AnsibleModule(argument_spec={
    'container': {'type': 'str'},
    'argv': {'type': 'list', 'elements': 'str'},
    'env': {'type': 'dict', 'default': {}},
})
argv = module.params['argv']
if '-i' in argv:
    module.exit_json(changed=False, rc=0, stdout='', stdout_lines=[])
query = argv[argv.index('-Q') + 1] if '-Q' in argv else ''
if 'WHERE name NOT IN' in query:
    module.exit_json(changed=False, rc=0, stdout='Northwind', stdout_lines=['Northwind'])
module.exit_json(changed=False, rc=0, stdout='', stdout_lines=[])
""",
            encoding="utf-8",
        )
        module_path.chmod(0o755)

        callback_dir = tmp_path / "callbacks"
        callback_dir.mkdir()
        callback_result = tmp_path / "import-result.json"
        (callback_dir / "capture_restore.py").write_text(
            """from pathlib import Path
import json
import os
from ansible.plugins.callback import CallbackBase

class CallbackModule(CallbackBase):
    CALLBACK_VERSION = 2.0
    CALLBACK_TYPE = 'aggregate'
    CALLBACK_NAME = 'capture_restore'
    CALLBACK_NEEDS_ENABLED = True

    def v2_runner_on_ok(self, result, **kwargs):
        task = result._task
        argv = task.args.get('argv', [])
        if task.action.endswith('.docker_container_exec') and '-i' in argv:
            Path(os.environ['MSSQL_IMPORT_RESULT']).write_text(
                json.dumps({'changed': result._result.get('changed')}), encoding='utf-8'
            )
""",
            encoding="utf-8",
        )

        data_dir = tmp_path / "mssql"
        (data_dir / "backup").mkdir(parents=True)
        playbook = tmp_path / "restore-samples.yml"
        playbook.write_text(
            yaml.safe_dump(
                [
                    {
                        "hosts": "localhost",
                        "gather_facts": False,
                        "vars": {
                            "mssql_docker_container_name": "fixture",
                            "mssql_docker_sa_password": "fixture-database-secret",
                            "mssql_docker_data_dir": str(data_dir),
                            "mssql_docker_sample_databases": [
                                {
                                    "name": "Northwind",
                                    "url": f"http://127.0.0.1:{server.server_port}/Northwind.sql",
                                    "type": "sql",
                                }
                            ],
                            "ansible_python_interpreter": sys.executable,
                        },
                        "tasks": [
                            {
                                "ansible.builtin.import_tasks": str(
                                    ROOT / "roles/mssql_docker/tasks/restore_samples.yml"
                                )
                            }
                        ],
                    }
                ],
                sort_keys=False,
            ),
            encoding="utf-8",
        )

        environment = {
            "PATH": os.environ.get("PATH", ""),
            "HOME": str(tmp_path),
            "ANSIBLE_LOCAL_TEMP": str(tmp_path),
            **{
                "ANSIBLE_COLLECTIONS_PATH": str(collections),
                "ANSIBLE_CALLBACK_PLUGINS": str(callback_dir),
                "ANSIBLE_CALLBACKS_ENABLED": "capture_restore",
                "ANSIBLE_STDOUT_CALLBACK": "default",
                "MSSQL_IMPORT_RESULT": str(callback_result),
            },
        }
        result = subprocess.run(
            [ansible_playbook, "-i", "localhost,", "-c", "local", str(playbook)],
            cwd=ROOT,
            env=environment,
            capture_output=True,
            text=True,
            timeout=90,
            check=False,
        )
        assert result.returncode == 0, "MSSQL task fixture did not complete"
        assert json.loads(callback_result.read_text(encoding="utf-8")) == {"changed": True}
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)
