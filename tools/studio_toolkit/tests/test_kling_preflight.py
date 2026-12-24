import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parent.parent.parent.parent
CLI = PLUGIN_ROOT / "tools" / "studio_toolkit" / "cli.py"


VALID_T2V = """\
SCENE CONTEXT
A 6-second slice-of-life film, 16:9, WITH CUTS: two shots joined by one hard cut.

CAST
INES: a woman of about twenty-eight, slim, olive skin, jaw-length black hair, camel coat.

SHOT 1 (0-3s) - opening
Medium shot of INES looking out the window. No dialogue.

SHOT 2 (3-6s) - close-up
CUT. Close on INES smiling gently. INES, soft: {Let's go.}

AUDIO: quiet room tone only. No music. No subtitles.
"""

BAD_T2V_TAG = VALID_T2V + "\n<<<image_1>>> is INES.\n"

VALID_REFS = """\
REFERENCES
<<<image_1>>> is the reference sheet of INES.
<<<image_2>>> is the reference sheet of ARTURO.
<<<image_3>>> is the location plate of the workshop.

SHOT 1 (0-3s) - opening
Wide shot in the workshop. INES holds the watch in her LEFT hand.

SHOT 2 (3-6s) - reaction
CUT. Close on ARTURO nodding. ARTURO, warm: {Ready.}

SOUND: room tone only. No music.
"""

BAD_REFS_OOR = VALID_REFS + "\n<<<image_4>>> is an extra prop.\n"

BAD_TIMELINE_AND_SPEECH = """\
CAST
INES: a woman of about twenty-eight.

SHOT 1 (0-2s) - rush
INES, excited: {One two three four five six seven eight nine ten.}

SHOT 2 (1-5s) - overlap
INES nods quietly.

AUDIO: room tone. No subtitles.
"""


def run_preflight(prompt_text, *extra_args):
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as tmp:
        tmp.write(prompt_text)
        tmp_path = Path(tmp.name)
    try:
        return subprocess.run(
            [sys.executable, str(CLI), "preflight", str(tmp_path), *extra_args],
            capture_output=True,
            text=True,
        )
    finally:
        tmp_path.unlink(missing_ok=True)


class TestKlingPreflight(unittest.TestCase):
    def test_valid_t2v_passes(self):
        res = run_preflight(VALID_T2V, "--seconds", "6", "--refs", "0", "--strict")
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        self.assertIn("PASS — 0 FAIL", res.stdout)

    def test_t2v_rejects_reference_tags(self):
        res = run_preflight(BAD_T2V_TAG, "--seconds", "6", "--refs", "0", "--strict")
        self.assertNotEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        self.assertIn("Reference tags found", res.stdout)

    def test_valid_refs_passes(self):
        res = run_preflight(VALID_REFS, "--seconds", "6", "--refs", "3", "--strict")
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        self.assertIn("PASS — 0 FAIL", res.stdout)
        self.assertIn("Reference tags valid for --refs 3", res.stdout)

    def test_refs_rejects_out_of_range(self):
        res = run_preflight(BAD_REFS_OOR, "--seconds", "6", "--refs", "3", "--strict")
        self.assertNotEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        self.assertIn("Out-of-range reference tag", res.stdout)

    def test_timeline_overlap_and_speech_rate_fail(self):
        res = run_preflight(BAD_TIMELINE_AND_SPEECH, "--seconds", "5", "--refs", "0", "--strict")
        self.assertNotEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        self.assertIn("Overlap", res.stdout)
        self.assertIn("per second", res.stdout)


if __name__ == "__main__":
    unittest.main()
