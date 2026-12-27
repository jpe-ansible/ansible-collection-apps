from pathlib import Path

import jinja2
import yaml

ROLE = Path(__file__).resolve().parents[1] / "roles/n8n_docker"


class _Placeholder(jinja2.Undefined):
    def __str__(self):
        return "x"


def _environment(**values):
    env = jinja2.Environment(trim_blocks=True, undefined=_Placeholder)
    template = env.from_string((ROLE / "templates/docker-compose.yml.j2").read_text())
    compose = yaml.safe_load(template.render(n8n_docker_app_service="n8n", **values))
    return compose["services"]["n8n"]["environment"]


def test_outbound_calls_use_the_proxy_only_when_one_is_set():
    proxied = _environment(n8n_docker_proxy_url="http://proxy:8888", n8n_docker_no_proxy="direct.test")
    assert [proxied[k] for k in ("HTTP_PROXY", "HTTPS_PROXY", "NO_PROXY")] == [
        "http://proxy:8888", "http://proxy:8888", "direct.test"
    ]
    assert not {"HTTP_PROXY", "HTTPS_PROXY", "NO_PROXY"} & _environment(n8n_docker_proxy_url="").keys()
