"""zammad-clerk writes only its declared groups and only reads its second list."""

from __future__ import annotations

import json
import os
import shutil
import subprocess

import pytest

from app_agent_helpers import ROOT, _yaml

FRAGMENT = ROOT / "roles/zammad/files/zammad_bootstrap/20-groups-and-tokens.rb"
DEFAULTS = "roles/zammad/defaults/main/01-github-sso-content.yml"

# In-memory stand-ins for the two Zammad models the access block uses.
HARNESS = r"""
require 'json'
Row = Struct.new(:name)
class Group
  def self.find_by!(cond); Row.new(cond[:name]); end
end
class User
  attr_accessor :group_names_access_map
  def initialize; @group_names_access_map = { 'Security IDS' => ['full'] }; end
  def save!; end
end
groups = %w[Incidents Media Acceptance]
triage_user = User.new
clerk_user = User.new
changed = false
eval(File.read(ARGV[0]), binding)
puts JSON.generate([clerk_user.group_names_access_map, triage_user.group_names_access_map])
"""


def _run(tmp_path, write, read) -> subprocess.CompletedProcess:
    ruby = shutil.which("ruby")
    if ruby is None:
        pytest.skip("ruby is not available in this environment")
    text = FRAGMENT.read_text(encoding="utf-8")
    block = text[text.index("clerk_group_names = JSON.parse") : text.index("# --- Severity")]
    (tmp_path / "block.rb").write_text(block, encoding="utf-8")
    (tmp_path / "harness.rb").write_text(HARNESS, encoding="utf-8")
    return subprocess.run(
        [ruby, str(tmp_path / "harness.rb"), str(tmp_path / "block.rb")],
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
        env={**os.environ, "ZAMMAD_CLERK_GROUPS": json.dumps(write), "ZAMMAD_CLERK_READ_GROUPS": json.dumps(read)},
    )


def test_the_second_list_grants_read_only_and_replaces_other_access(tmp_path):
    result = _run(tmp_path, ["Incidents", "Acceptance"], _yaml(DEFAULTS)["zammad_clerk_read_groups"])
    assert result.returncode == 0, result.stderr
    clerk, triage = json.loads(result.stdout)
    write = ["create", "change", "read"]
    assert clerk == {"Incidents": write, "Acceptance": write, "Media": ["read"]}
    assert set(map(tuple, triage.values())) == {("read",)}


def test_a_group_in_both_lists_is_refused(tmp_path):
    result = _run(tmp_path, ["Incidents"], ["Incidents"])
    assert result.returncode != 0
    assert "either written or only read" in result.stderr
