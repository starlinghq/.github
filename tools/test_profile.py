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

    def test_example_versions(self):
        source = (self.root / 'profile/README.md').read_text(encoding='utf8')
        current, _, legacy = source.partition('### Using Starling 0.5.0')
        examples = check.ORG + 'StarlingExamples/tree/main/'
        self.assertIn(examples + 'ReceiptReader', current)
        self.assertNotIn(examples + 'ReceiptReader', legacy)
        for name in ('SiteReader', 'FeedbackRadar'):
            self.assertIn(examples + name, legacy)
            self.assertNotIn(examples + name, current)

    def test_relative(self):
        with (self.root / 'README.md').open('a') as f:
            f.write('\n[real](profile/README.md) [bad](profile/gone.md)\n')
        self.assertIn('profile/gone.md', self.errors())
        self.assertNotIn('profile/README.md', self.errors())

    def test_symlinked_root_preserves_containment(self):
        alias = self.root / 'alias'
        try:
            alias.symlink_to(self.root.resolve(), target_is_directory=True)
        except OSError as exc:
            self.skipTest(f'directory symlink unavailable: {exc}')
        with (self.root / 'README.md').open('a') as f:
            f.write('\n[inside](profile/README.md) [outside](../)\n')
        _, errors = check.inventory(alias)
        self.assertEqual(errors, ['README.md: missing or outside repository ../'])

    @patch.object(check, 'fetch')
    def test_supplemental_timeout_keeps_probe_failure(self, fetch):
        missing = check.ORG + 'missing'
        org = check.ORG.rstrip('/')
        catalog = check.RAW + 'starling/tag/docs/catalog/README.md'

        def respond(url):
            if url == missing:
                raise HTTPError(url, 404, 'Not Found', {}, None)
            if url == org:
                raise TimeoutError('timed out')
            return url, b''

        fetch.side_effect = respond
        lock = dict(sources={}, packages={}, badges={}, tag='tag', profiles={}, capabilities={})
        errors = check.live({missing}, lock)
        self.assertTrue(any(missing in e and '404' in e for e in errors), errors)
        self.assertTrue(any(org in e and 'timed out' in e for e in errors), errors)
        fetch.assert_any_call(catalog)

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
