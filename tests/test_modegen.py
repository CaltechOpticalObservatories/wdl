"""Regression tests for mode generation from ACF defaults and mode overrides."""

import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from wdl.modegen import Modegen


class ModegenTest(unittest.TestCase):
    """Check the generated sections, including values inherited from the ACF."""

    @staticmethod
    def _render(defaults, overrides):
        with tempfile.TemporaryDirectory() as directory:
            acf = Path(directory) / "test.acf"
            modes = Path(directory) / "test.modes"
            acf.write_text("[CONFIG]\n" + defaults, encoding="utf-8")
            modes.write_text(
                "[MODE_DEFAULT]\n[MODE_SCIENCE]\n" + overrides, encoding="utf-8"
            )
            with redirect_stdout(io.StringIO()):
                generator = Modegen(modes, acf)
            output = io.StringIO()
            with redirect_stdout(output):
                generator.write()
            return output.getvalue()

    def test_padded_acf_key(self):
        """Spaces around the ACF delimiter should not change the default."""
        output = self._render("LINECOUNT    = 1024\n", "ACF:LINECOUNT=2048\n")
        self.assertEqual(
            output,
            "[MODE_DEFAULT]\nACF:LINECOUNT=1024\n"
            "[MODE_SCIENCE]\nACF:LINECOUNT=2048\n",
        )

    def test_padded_mode_keys_and_tapline_count(self):
        """A padded TAPLINE override still contributes to the mode's count."""
        defaults = 'TAPLINE0="AM39L,1,100"\nTAPLINES=2\n'
        output = self._render(defaults, 'ACF:TAPLINE0\t = "AM40L,1,100"\n')
        self.assertIn('ACF:TAPLINE0="AM40L,1,100"\nACF:TAPLINES=1\n', output)
        self.assertIn('ACF:TAPLINE0="AM39L,1,100"\nACF:TAPLINES=2\n', output)

    def test_embedded_equals(self):
        """Keep matching the last equals sign when a key contains one."""
        output = self._render('LINE0="GAIN=10"\n', 'ACF:LINE0="GAIN = 20"\n')
        self.assertIn('ACF:LINE0="GAIN=10"\n', output)
        self.assertIn('ACF:LINE0="GAIN=20"\n', output)
