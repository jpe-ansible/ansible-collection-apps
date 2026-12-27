"""Render the NOMAD compose template and check its published services."""

import json
from pathlib import Path

import pytest
import yaml
from jinja2 import Environment, FileSystemLoader, StrictUndefined

ROOT = Path(__file__).resolve().parents[1]
ROLE = ROOT / "roles" / "nomad"

BASE = {
    "nomad_version": "1.36.1",
    "nomad_image": "ghcr.io/crosstalk-solutions/project-nomad:v1.36.1",
    "nomad_updater_image": "ghcr.io/crosstalk-solutions/project-nomad-sidecar-updater:v1.36.1",
    "nomad_disk_collector_image": "ghcr.io/crosstalk-solutions/project-nomad-disk-collector:v1.36.1",
    "nomad_log_image": "amir20/dozzle:v10.0",
    "nomad_database_image": "mysql:8.0",
    "nomad_cache_image": "redis:7-alpine",
    "nomad_data_dir": "/srv/nomad",
    "nomad_storage_dir": "/srv/nomad/storage",
    "nomad_database_dir": "/srv/nomad/mysql",
    "nomad_cache_dir": "/srv/nomad/redis",
    "nomad_web_port": 8080,
    "nomad_log_port": 9999,
    "nomad_public_url": "https://example.invalid",
}


def _render(name: str, **overrides) -> str:
    env = Environment(loader=FileSystemLoader(ROLE / "templates"), undefined=StrictUndefined)
    return env.get_template(name).render(**{**BASE, **overrides})


def _compose(**overrides) -> dict:
    return yaml.safe_load(_render("docker-compose.yml.j2", **overrides))


@pytest.mark.parametrize("web_port", [8080, 9090])
def test_only_the_admin_and_loopback_log_viewer_publish_ports(web_port):
    services = _compose(nomad_web_port=web_port)["services"]
    published = {name: service.get("ports", []) for name, service in services.items()}

    assert published["admin"] == [f"{web_port}:8080"]
    assert published["dozzle"] == ["127.0.0.1:9999:8080"]
    assert {name for name, ports in published.items() if ports} == {"admin", "dozzle"}


def test_no_ai_service_is_in_the_rendered_compose():
    services = _compose()["services"]
    rendered = json.dumps(services).lower()

    assert "ollama" not in services
    assert "qdrant" not in services
    assert "translate" not in services
    assert "model" not in services
    assert "ollama" not in rendered
    assert "qdrant" not in rendered
    assert "translate" not in rendered
    assert "model" not in rendered


def test_admin_uses_the_public_url_and_role_storage_paths():
    services = _compose()["services"]
    environment = services["admin"]["environment"]

    assert "URL=https://example.invalid" in environment
    assert "/srv/nomad/storage:/app/storage" in services["admin"]["volumes"]
    assert "/srv/nomad/mysql:/var/lib/mysql" in services["mysql"]["volumes"]
    assert "/srv/nomad/redis:/data" in services["redis"]["volumes"]


def test_passwords_stay_out_of_compose_and_in_the_private_env_file():
    rendered = _render("docker-compose.yml.j2")
    for secret_name in ("NOMAD_APP_KEY", "NOMAD_DB_PASSWORD", "NOMAD_DB_ROOT_PASSWORD"):
        assert f"{secret_name}=" not in rendered
        assert f"${{{secret_name}}}" in rendered

    env = _render(
        "env.j2",
        nomad_app_key="fixture-app-key",
        nomad_db_password="fixture-db-pw",
        nomad_db_root_password="fixture-root-pw",
    )
    assert "NOMAD_APP_KEY=fixture-app-key" in env
    assert "NOMAD_DB_PASSWORD=fixture-db-pw" in env
    assert "NOMAD_DB_ROOT_PASSWORD=fixture-root-pw" in env
