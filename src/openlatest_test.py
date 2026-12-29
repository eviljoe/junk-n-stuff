import io
import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import ANY, patch

import openlatest


class OpenLatestTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)

    def run_main(self, *args):
        output = io.StringIO()
        errors = io.StringIO()
        argv = ['openlatest', '-H', *args, str(self.directory)]
        with patch('sys.argv', argv), patch.object(openlatest, 'open_file') as opener:
            with redirect_stdout(output), redirect_stderr(errors):
                openlatest.main()
        return output.getvalue(), errors.getvalue(), opener

    def test_print_only_outputs_the_latest_basename(self):
        older = self.directory / 'z.txt'
        older.touch()
        os.utime(older, (1000000000, 1000000000))
        (self.directory / 'new file.txt').touch()

        output, errors, opener = self.run_main('--print')
        self.assertEqual(output, 'new file.txt\n')
        self.assertEqual(errors, '')
        opener.assert_not_called()

    def test_print_respects_name_order(self):
        (self.directory / 'Z.txt').touch()
        (self.directory / 'a.txt').touch()

        output, _, opener = self.run_main('-p', '--name')
        self.assertEqual(output, 'Z.txt\n')
        opener.assert_not_called()

    def test_empty_directory_keeps_diagnostic_on_stderr(self):
        output, errors, opener = self.run_main('-p')
        self.assertEqual(output, '')
        self.assertEqual(errors, 'No latest file.\n')
        opener.assert_not_called()

    def test_default_still_opens_the_file(self):
        latest = self.directory / 'example.txt'
        latest.touch()

        _, _, opener = self.run_main()
        opener.assert_called_once_with(ANY, str(latest))
