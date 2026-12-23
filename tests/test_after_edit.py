"""Distribution and view checks only. The prose tasks require separate reading."""
import json
import runpy
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
FOLDERS = (ROOT / 'skills/strannik', ROOT / 'locales/ru/skills/strannik')


class AfterEditTests(unittest.TestCase):
    def setUp(self):
        self.items = json.loads((ROOT / 'examples/shorten.json').read_text(encoding='utf-8'))

    def test_installed_notes_are_current_and_reachable(self):
        version = (ROOT / 'VERSION').read_text(encoding='utf-8').strip()
        for folder in FOLDERS:
            notes = (folder / 'CHANGELOG.md').read_text(encoding='utf-8')
            self.assertIn('(CHANGELOG.md)', (folder / 'SKILL.md').read_text(encoding='utf-8'))
            self.assertEqual(notes.splitlines()[2].split()[1], version)
            self.assertIn('(references/two-lines.md)', notes)
            self.assertIn('`--joins`', notes)
            self.assertIn('`--nearest`', notes)

    def test_no_activity_keeps_the_crossing(self):
        for folder in FOLDERS:
            read = runpy.run_path(str(folder / 'scripts/read_guide.py'))['read_view']
            rows = read(self.items, 'route', skip=['look'])
            self.assertEqual([r['section'] for r in rows], ['fork', 'cross', 'shed'])
            self.assertIn(['route', 'Follow the footbridge for six minutes.'], rows[1]['blocks'])
            self.assertNotIn('hooks', str(read(self.items, 'story', skip=['look'])))

    def test_no_crossing_keeps_the_local_exit_and_activity(self):
        for folder in FOLDERS:
            module = runpy.run_path(str(folder / 'scripts/read_guide.py'))
            skip = ['cross', 'shed']
            rows = module['read_view'](self.items, 'route', skip=skip)
            cues = [t for row in rows for role, t in row['blocks'] if role == 'route']
            self.assertEqual(cues, ['The lane ends at the north exit.'])
            self.assertIn('hooks', str(module['read_view'](self.items, 'story', skip=skip)))
            # The immediately preceding section is a story, so its command is null.
            # A null join is not proof that earlier directions were removed.
            join, = module['review_joins'](self.items, skip)
            self.assertEqual(join['before'], {'section': 'look', 'route': None})
            self.assertIsNone(join['after'])
            stale = self.items + []
            stale[1] = ['fork', 'route', 'Cross the footbridge now.']
            self.assertEqual(module['review_joins'](stale, skip), [join])
            self.assertNotEqual(module['read_view'](stale, 'route', skip=skip), rows)

    def test_nearest_distinguishes_identical_immediate_joins(self):
        for folder in FOLDERS:
            review = runpy.run_path(str(folder / 'scripts/read_guide.py'))['review_joins']
            skip = ['cross', 'shed']
            stale = self.items.copy()
            stale[1] = ['fork', 'route', 'Cross the footbridge now.']
            for items in (stale, self.items):
                result, = review(items, skip, nearest=True)
                self.assertEqual(result['nearest_before'], {'section': 'fork', 'route': items[1][2]})
                self.assertIsNone(result['nearest_after'])
                plain = {k: v for k, v in result.items() if not k.startswith('nearest_')}
                self.assertEqual([plain], review(items, skip))

    def test_skipped_directions_do_not_leak_across_multiple_cuts(self):
        items = [['A', 'route', '1'], ['A', 'route', '2'], ['B', 'route', 'skip1'],
                 ['C', 'story', 'pause'], ['D', 'route', 'skip2'], ['E', 'caption', 'caption'],
                 ['F', 'route', '3'], ['F', 'route', '4']]
        for folder in FOLDERS:
            review = runpy.run_path(str(folder / 'scripts/read_guide.py'))['review_joins']
            results = review(items, ['B', 'D'], nearest=True)
            self.assertEqual(len(results), 2)
            for row in results:
                self.assertEqual(row['nearest_before'], {'section': 'A', 'route': '2'})
                self.assertEqual(row['nearest_after'], {'section': 'F', 'route': '3'})
            for row in review(items, ['A', 'B', 'D', 'F'], nearest=True):
                self.assertIsNone(row['nearest_before'])
                self.assertIsNone(row['nearest_after'])

    def test_directions_when_one_cut_reaches_both_neighbours(self):
        items = [['A', 'route', 'stay'], ['A', 'route', 'end'],
                 ['X', 'route', 'remove'], ['Z', 'route', 'next']]
        for folder in FOLDERS:
            review = runpy.run_path(str(folder / 'scripts/read_guide.py'))['review_joins']
            join, = review(items, ['X', 'X'], nearest=True)
            self.assertEqual(join['before'], join['nearest_before'])
            self.assertEqual(join['before']['route'], 'end')
            self.assertEqual(join['after'], join['nearest_after'])
            self.assertEqual(join['after']['route'], 'next')

    def test_fixed_start_boundary_with_admission_still_open(self):
        sample = json.loads((ROOT / 'examples/day.json').read_text(encoding='utf-8'))
        for folder in FOLDERS:
            check = runpy.run_path(str(folder / 'scripts/check_day.py'))['check']
            for delay, status, ready, margin in [(3, 'FITS', '10:30', 0), (4, 'MISSED', '10:31', -1)]:
                stop = dict(sample['stops'][0], admit_by='10:35', queue=delay)
                result = check(dict(sample, stops=[stop]))
                self.assertEqual(result['status'], status)
                row, = result['rows']
                self.assertEqual(row['ready'], ready)
                self.assertEqual(row['slack_min']['entry'], margin)
                if margin < 0:
                    self.assertNotIn('start', row)
                else:
                    self.assertEqual(row['start'], '10:30')

    def test_cli_requires_explicit_opt_in(self):
        for folder in FOLDERS:
            cli = [sys.executable, '-B', str(folder / 'scripts/read_guide.py')]
            data = json.dumps(self.items).encode()
            for args in (['route', '--nearest'], ['story', '--skip', 'look', '--joins', '--nearest'],
                         ['route', '--joins', '--nearest', '--start', 'look', '--skip', 'cross']):
                run = subprocess.run(cli + args, input=data, capture_output=True, timeout=10)
                self.assertEqual(run.returncode, 2)
                self.assertEqual(run.stdout, b'')
            args = ['route', '--skip', 'fork', '--joins', '--nearest']
            run = subprocess.run(cli + args, input=data, capture_output=True, timeout=10, check=True)
            row, = json.loads(run.stdout)
            self.assertIsNone(row['nearest_before'])
            self.assertEqual(row['nearest_after']['section'], 'cross')
