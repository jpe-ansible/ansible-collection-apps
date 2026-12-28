"""The SSO account opens tickets of every incident group; the scoped agent accounts get none here."""

from __future__ import annotations

import json
import shutil
import subprocess

import pytest

from app_agent_helpers import ROOT

FRAGMENT = ROOT / "roles/zammad/files/zammad_bootstrap/20-groups-and-tokens.rb"

HARNESS = r"""
require 'json'
Row = Struct.new(:id, :name)
class Group
  def self.find_by(cond); Row.new(cond[:name], cond[:name]); end
end
class User
  attr_accessor :id, :email, :group_names_access_map
  def initialize(id); @id = id; @email = id; @group_names_access_map = {}; end
  def group_ids_access(_); @group_names_access_map.keys; end
  def save!; end
end
groups = %w[Incidents Media]
admin, sso_user = User.new('admin'), User.new('sso')
service_users = %w[service write triage clerk].map { |id| User.new(id) }
agent_write_email, triage_email, clerk_email = %w[write triage clerk]
changed = false
eval(File.read(ARGV[0]), binding)
puts JSON.generate([admin, sso_user, *service_users].to_h { |u| [u.id, u.group_names_access_map] })
"""


def test_the_sso_account_gets_every_incident_group(tmp_path):
    ruby = shutil.which("ruby")
    if ruby is None:
        pytest.skip("ruby is not available in this environment")
    text = FRAGMENT.read_text(encoding="utf-8")
    block = text[text.index("agent_write_user = ") : text.index("# The dedicated app-agent writer")]
    (tmp_path / "block.rb").write_text(block, encoding="utf-8")
    (tmp_path / "harness.rb").write_text(HARNESS, encoding="utf-8")
    result = subprocess.run(
        [ruby, str(tmp_path / "harness.rb"), str(tmp_path / "block.rb")],
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    full = {"Incidents": ["full"], "Media": ["full"]}
    access = json.loads(result.stdout)
    assert access == {"admin": full, "sso": full, "service": full, "write": {}, "triage": {}, "clerk": {}}
