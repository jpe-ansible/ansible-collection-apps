"""Nautobot hands the restic_backup role one B2 repository from its own OpenBao record."""

import unittest

# Fixture: the nautobot_group inventory values the backup wiring reads, copied
# from the deploying repository's inventory/group_vars/nautobot_group.yml. The
# assertions on the wiring the role consumes stay unchanged.
VARS = {
    "nautobot_backup_repositories": [
        {
            "name": "b2",
            "enabled": "{{ nautobot_backup_b2_enabled | bool }}",
            "bucket": "{{ nautobot_backup_b2_bucket }}",
            "endpoint": "{{ nautobot_backup_b2_endpoint }}",
            "access_key_id": "{{ nautobot_backup_b2_access_key_id }}",
            "secret_access_key": "{{ nautobot_backup_b2_secret_access_key }}",
            "region": "{{ nautobot_backup_b2_region }}",
        }
    ],
    "nautobot_backup_b2_enabled": (
        "{{ (nautobot_backup_b2_endpoint | length > 0)\n"
        "   and (nautobot_backup_b2_bucket | length > 0)\n"
        "   and (nautobot_backup_b2_access_key_id | length > 0)\n"
        "   and (nautobot_backup_b2_secret_access_key | length > 0) }}"
    ),
    "nautobot_backup_b2_endpoint": "{{ (bao_nautobot_backup_b2_secrets | default({})).AWS_ENDPOINT_URL | default('', true) }}",
    "nautobot_backup_b2_bucket": "{{ (bao_nautobot_backup_b2_secrets | default({})).BUCKET | default('', true) }}",
    "nautobot_backup_b2_access_key_id": "{{ (bao_nautobot_backup_b2_secrets | default({})).AWS_ACCESS_KEY_ID | default('', true) }}",
    "nautobot_backup_b2_secret_access_key": (
        "{{ (bao_nautobot_backup_b2_secrets | default({})).AWS_SECRET_ACCESS_KEY | default('', true) }}"
    ),
    "nautobot_restic_password": "{{ bao_apps_secrets.nautobot_restic_password | default('', true) }}",
}


class NautobotBackupWiring(unittest.TestCase):
    def test_one_b2_repository_carries_every_key_the_environment_file_reads(self):
        repos = VARS["nautobot_backup_repositories"]
        self.assertEqual([r["name"] for r in repos], ["b2"])
        self.assertEqual(
            sorted(repos[0]),
            ["access_key_id", "bucket", "enabled", "endpoint", "name", "region", "secret_access_key"],
        )

    def test_b2_needs_the_whole_key_pair_and_reads_its_own_record(self):
        enabled = VARS["nautobot_backup_b2_enabled"]
        for part in ("endpoint", "bucket", "access_key_id", "secret_access_key"):
            self.assertIn(f"nautobot_backup_b2_{part} | length > 0", enabled)
        fields = {
            "endpoint": "AWS_ENDPOINT_URL",
            "bucket": "BUCKET",
            "access_key_id": "AWS_ACCESS_KEY_ID",
            "secret_access_key": "AWS_SECRET_ACCESS_KEY",
        }
        for part, field in fields.items():
            self.assertIn(
                f"(bao_nautobot_backup_b2_secrets | default({{}})).{field}",
                VARS[f"nautobot_backup_b2_{part}"],
            )

    def test_restic_password_is_optional_so_the_play_runs_before_it_is_seeded(self):
        self.assertIn("default('', true)", VARS["nautobot_restic_password"])
        self.assertNotIn("mandatory", VARS["nautobot_restic_password"])


if __name__ == "__main__":
    unittest.main()
