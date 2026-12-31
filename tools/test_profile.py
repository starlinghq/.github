import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

import check_profile as check


class Checks(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        for name in ('README.md', 'CODE_OF_CONDUCT.md'):
            shutil.copy(check.ROOT / name, self.root)
        shutil.copytree(check.ROOT / 'profile', self.root / 'profile')
        self.lock = json.loads((check.ROOT / 'tools/profile.json').read_text())

    def errors(self):
        return '\n'.join(check.offline(self.root, self.lock)[1])

    def test_baseline(self):
        self.assertEqual(self.errors(), '')

    def test_relative(self):
        with (self.root / 'README.md').open('a') as f:
            f.write('\n[real](profile/README.md) [bad](profile/gone.md)\n')
        self.assertIn('profile/gone.md', self.errors())
        self.assertNotIn('profile/README.md', self.errors())

    def test_missing_banner(self):
        (self.root / 'profile/banner-dark.svg').unlink()
        self.assertIn('dark banner', self.errors())

    def test_claim(self):
        with (self.root / 'profile/README.md').open('a') as f:
            f.write('\nAll profiles are stable.')
        self.assertIn('profile changed', self.errors())

    def test_capability_cannot_move_between_profiles(self):
        lock = {'profiles': {'a': 'stable', 'b': 'stable'},
                'capabilities': {'pkg': {'a': {'classification': 'Experimental'}}}}
        source = ('ProfileId = "a", Maturity = ProfileMaturity.Stable, '
                  'ProfileId = "b", Maturity = ProfileMaturity.Stable, '
                  '["classification"] = Status.Experimental,')
        errors = check.verify_scope(lock, '| [a](x) | task | stable |\n| [b](x) | task | stable |',
                                    {'pkg': source})
        self.assertEqual(errors, ['a: expected classification=Experimental'])

    @patch.object(check.time, 'sleep')
    @patch.object(check, 'build_opener')
    def test_bounded(self, opener, sleep):
        url = check.ORG + 'starling'
        for code, attempts in [(404, 1), (503, 3)]:
            opener.reset_mock()
            opener.return_value.open.side_effect = HTTPError(url, code, 'error', {}, None)
            self.assertTrue(check.probe((url, '')).startswith('FAIL '))
            self.assertEqual(opener.return_value.open.call_count, attempts)


if __name__ == '__main__':
    unittest.main()
