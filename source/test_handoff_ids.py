"""T-008: HANDOFF record IDs are unique and well-formed (H-<n> for 製作A's main line, HB-/HC-<n> on B/C branches)."""
from pathlib import Path
import re
import unittest

HANDOFF = Path(__file__).resolve().parent.parent / 'HANDOFF.md'
HEADING = re.compile(r'^### (\S+) ｜', re.M)
VALID = re.compile(r'^H[BC]?-\d{3,}$')


@unittest.skipUnless(HANDOFF.exists(), 'HANDOFF.md is only in the repo, not in a build folder')
class HandoffIdTests(unittest.TestCase):
    def ids(self):
        return [i for i in HEADING.findall(HANDOFF.read_text(encoding='utf-8')) if i != 'H-xxx']   # H-xxx: the template.

    def test_ids_are_unique(self):
        seen, duplicates = set(), []
        for ident in self.ids():
            if ident in seen:
                duplicates.append(ident)
            seen.add(ident)
        self.assertEqual(duplicates, [])

    def test_ids_use_a_known_prefix(self):
        self.assertEqual([i for i in self.ids() if not VALID.match(i)], [])


if __name__ == '__main__':
    unittest.main()
