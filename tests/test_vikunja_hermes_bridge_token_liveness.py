"""A Vikunja token titled `hermes-bridge-<user>` existing does not prove the
value stored at openbao_path still authenticates. Before this fix, "Mint API
token" skipped whenever a titled token existed, so a missing or refused
stored value was never replaced and "Publish the minted token to OpenBao"
then had nothing new to write — a clean recap with no real work done.

These render the REAL expressions out of the task file, never a
reimplementation.
"""

import re
import unittest

from vikunja_hermes_task_support import (
    MINT_TASK,
    RESOLVE_TASK,
    all_true,
    defaults,
    find,
    render_template,
)


class ResolveStoredToken(unittest.TestCase):
    TASK = RESOLVE_TASK

    def _resolve(self, bao_json):
        return render_template(
            find(self.TASK)["ansible.builtin.set_fact"]["vikunja_hermes_stored_token"],
            {
                "vikunja_hermes_bao_current": {"json": bao_json},
                "vikunja_hermes_identity": {"kv_field": "DONNA_VIKUNJA_API_TOKEN"},
            },
        )

    def test_only_the_declared_field_resolves_a_value(self):
        # Today's real case: ai/donna holds other fields, never this one.
        cases = [
            ("field present", {"data": {"data": {"DONNA_VIKUNJA_API_TOKEN": "tk_live"}}}, "tk_live"),
            ("field missing", {"data": {"data": {"OTHER_FIELD": "x"}}}, ""),
            ("path 404", {"errors": []}, ""),
        ]
        for label, bao_json, expected in cases:
            with self.subTest(case=label):
                self.assertEqual(self._resolve(bao_json), expected)

    def _resolve_id(self, bao_json):
        return render_template(
            find(self.TASK)["ansible.builtin.set_fact"]["vikunja_hermes_stored_token_id"],
            {
                "vikunja_hermes_bao_current": {"json": bao_json},
                "vikunja_hermes_identity": {"kv_field": "DONNA_VIKUNJA_API_TOKEN"},
            },
        )

    def test_the_id_field_follows_the_token_field(self):
        cases = [
            ("sibling key present", {"DONNA_VIKUNJA_API_TOKEN": "tk_live", "DONNA_VIKUNJA_API_TOKEN_ID": 7}, 7),
            ("sibling key missing", {"DONNA_VIKUNJA_API_TOKEN": "tk_live"}, ""),
        ]
        for label, data, expected in cases:
            with self.subTest(case=label):
                self.assertEqual(self._resolve_id({"data": {"data": data}}), expected)


class MintFiresOnAStaleToken(unittest.TestCase):
    TASK = MINT_TASK

    def _fires(self, token_current):
        return all_true(
            find(self.TASK)["when"],
            {"vikunja_hermes_token_current": token_current},
        )

    def test_mint_fires_when_the_token_is_not_current(self):
        self.assertTrue(self._fires(False))

    def test_mint_is_skipped_when_the_token_is_current(self):
        self.assertFalse(self._fires(True))


class RecordStoredTokenUsable(unittest.TestCase):
    TASK = (
        "Record whether the stored token is usable for "
        "{{ vikunja_hermes_identity.username }}"
    )

    def _works(self, check_result):
        return render_template(
            find(self.TASK)["ansible.builtin.set_fact"]["vikunja_hermes_stored_token_works"],
            {"vikunja_hermes_stored_token_check": check_result},
        )

    def test_only_an_authenticated_answer_makes_the_stored_token_usable(self):
        cases = [
            # vikunja_hermes_stored_token was empty, so "Verify the stored
            # token..." was skipped by its own `when` and never registered
            # a .status — this is today's real ai/donna case.
            ("no check ran", {}, False),
            ("200", {"status": 200}, True),
            # Present but refused — a stale/foreign/revoked value.
            ("401", {"status": 401}, False),
        ]
        for label, check_result, usable in cases:
            with self.subTest(case=label):
                self.assertIs(bool(self._works(check_result)), usable)


class DeleteStaleTokenOnlyWhenNeeded(unittest.TestCase):
    TASK = "Delete the stale API token for {{ vikunja_hermes_identity.username }}"

    def _fires(self, token_current, existing_token_id):
        return all_true(
            find(self.TASK)["when"],
            {
                "vikunja_hermes_token_current": token_current,
                "vikunja_hermes_existing_token_id": existing_token_id,
            },
        )

    def test_the_delete_fires_only_for_a_stale_token_with_an_id(self):
        # Vikunja's token id is a JSON integer; `first | default('', true)`
        # on the parsed list yields that int (Ansible's own tagged int
        # subclass in real runs), never a string. A guard written as
        # `| length > 0` on a bare int shipped once because every other
        # case here passed a string, so the int case stays.
        cases = [
            ("not current, string id", (False, "42"), True),
            ("not current, int id", (False, 42), True),
            ("current", (True, "42"), False),
            ("nothing to delete", (False, ""), False),
        ]
        for label, (token_current, existing_token_id), fires in cases:
            with self.subTest(case=label):
                self.assertIs(self._fires(token_current, existing_token_id), fires)


class TokenListIsAlwaysFetched(unittest.TestCase):
    def test_listing_is_not_gated_on_the_stored_token(self):
        # Permission drift is only visible on the list, and the stored token
        # authenticating says nothing about it.
        task = find("List existing API tokens for {{ vikunja_hermes_identity.username }}")
        self.assertNotIn("when", task)


class ProbeEndpointStaysInScope(unittest.TestCase):
    """A stored token only ever holds the permissions
    vikunja_hermes_bridge_permissions grants (projects/tasks scopes, never
    `user`), so the liveness probe must hit a route inside that same set --
    otherwise a freshly-minted, fully working token reads 401/403 forever
    and the check can never report success. Derived from the real
    permissions var, not a hardcoded group name, so it breaks the moment
    the probe and the granted scopes drift apart again in either
    direction.
    """

    TASK = "Verify the stored token still authenticates for {{ vikunja_hermes_identity.username }}"

    def test_probe_path_is_a_granted_permission_group(self):
        url = find(self.TASK)["ansible.builtin.uri"]["url"]
        match = re.search(r"/api/v1/([a-z_]+)", url)
        assert match is not None, f"no /api/v1/<group> path in {url!r}"
        group = match.group(1)
        permissions = defaults()["vikunja_hermes_bridge_permissions"]
        self.assertIn(
            group,
            permissions,
            f"probe hits {group!r}, which vikunja_hermes_bridge_permissions "
            f"does not grant: {sorted(permissions)}",
        )
        self.assertTrue(
            permissions[group],
            f"{group!r} is granted but with no actions: {permissions[group]!r}",
        )


if __name__ == "__main__":
    unittest.main()
