"""Nautobot's part of the IP-authority contract (docs/IP_AUTHORITY.md).

Nautobot is an exempt owner: IPAM records addresses by definition, so its
files are not counted for address reads. `reserved_ip` is banned everywhere,
exempt owners included, so the Nautobot files are still scanned for it. The
repo-wide scan and the producer/pattern cases stay with the deploying
repository.
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCAN_ROOTS = ("roles/nautobot",)
SUFFIXES = {".yml", ".yaml", ".j2", ".py"}

RESERVED = re.compile(r"reserved_ip\b")

# Roles whose job is addresses (docs/IP_AUTHORITY.md, "Where IP-valued
# variables are still legitimate"). No limit.
EXEMPT = {
    "roles/nautobot/": "IPAM records addresses by definition",
}


def is_comment(line):
    stripped = line.lstrip()
    return stripped.startswith("#") or stripped.startswith("{#")


def scanned_files():
    """Every file below SCAN_ROOTS."""
    for top in SCAN_ROOTS:
        for path in sorted((ROOT / top).rglob("*")):
            yield path.relative_to(ROOT).as_posix(), path


def scan():
    """Every reserved_ip line in the scanned files."""
    reserved = []
    for rel, path in scanned_files():
        if path.suffix not in SUFFIXES or not path.is_file():
            continue
        lines = path.read_text(errors="replace").splitlines()
        for number, line in enumerate(lines, 1):
            if is_comment(line):
                continue
            if RESERVED.search(line):
                reserved.append("%s:%d" % (rel, number))
    return reserved


class IpAuthorityReads(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reserved = scan()

    def test_reserved_ip_stays_gone(self):
        self.assertEqual(
            [],
            self.reserved,
            "reserved_ip was removed on purpose; see docs/IP_AUTHORITY.md.",
        )

    def test_exempt_roles_exist(self):
        for prefix in EXEMPT:
            with self.subTest(role=prefix):
                self.assertTrue((ROOT / prefix).is_dir(), "%s does not exist" % prefix)


if __name__ == "__main__":
    unittest.main()
