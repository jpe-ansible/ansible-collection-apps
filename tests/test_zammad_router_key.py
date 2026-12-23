"""Zammad's AI provider authenticates with its own scoped router key, never
the shared router master key.

zammad_ai_provider_token (inventory/group_vars/zammad_group.yml, the value
that actually reaches the converge — role defaults are the molecule/dry-run
fallback) used to read bao_local_llm_secrets.LLM_ROUTER_MASTER_KEY directly.
It now reads bao_apps_secrets.zammad_llm_router_key, mandatory.
"""

from __future__ import annotations

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
ROLE_DEFAULTS = (REPO_ROOT / "roles" / "zammad" / "defaults" / "main" / "00-install-db-ai.yml").read_text()


def test_role_default_fallback_no_longer_names_the_shared_master_key() -> None:
    assert "LLM_ROUTER_MASTER_KEY" not in ROLE_DEFAULTS
