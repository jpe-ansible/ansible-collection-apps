"""The model of n8n's seed workflow is a lane name that the shared contract lists as served."""

import json
from pathlib import Path

import yaml
from ansible import constants as C

DEFAULTS = Path(__file__).resolve().parents[1] / "roles/n8n_docker/defaults/main.yml"
LANES = "ansible_collections/dryvist/homelab/roles/llm_roles/files/lanes.json"


def test_seed_model_is_a_served_lane():
    path = next(p for entry in C.COLLECTIONS_PATHS if (p := Path(entry).expanduser() / LANES).is_file())
    lanes = json.loads(path.read_text(encoding="utf-8"))
    model = yaml.safe_load(DEFAULTS.read_text(encoding="utf-8"))["n8n_docker_seed_model"]
    assert model in set(lanes["vocabulary"]) - set(lanes["pending"])
