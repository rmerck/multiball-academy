#!/usr/bin/env python3
"""The table converter's refusals: python3 -I tests/test_import_table.py"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "tables"))
sys.dont_write_bytecode = True

import import_table  # noqa: E402


def sounds(entry):
    """Converts a design that has this one effect."""
    builder = object.__new__(import_table.Builder)
    builder.files = set()
    builder.layout = {"tableId": "t"}
    music = [{"id": ident, "file": ident + ".wav"} for ident in import_table.MUSIC.values()]
    return builder.sounds({"sfx": [{"id": "sfx_x", "triggers": ["x"], **entry}], "music": music})


class Sounds(unittest.TestCase):
    def test_a_layer_of_another_file_goes_over(self):
        entry = {"file": "a.wav", "layers": [{"file": "b.wav"}]}
        self.assertEqual("x", sounds(entry)[0]["name"])

    def test_its_own_file_as_a_layer_is_refused(self):
        for entry in (
            {"file": "a.wav", "layers": [{"file": "a.wav"}]},
            {"file": "a.wav", "layers": [{"takes": ["b.wav", "a.wav"]}]},
            {"takes": ["a.wav"], "layers": [{"file": "a.wav"}]},
            {"strength": [{"from": 0, "takes": ["s.wav"]}], "layers": [{"file": "s.wav"}]},
        ):
            with self.subTest(entry=entry), self.assertRaisesRegex(SystemExit, "sfx_x"):
                sounds(entry)


if __name__ == "__main__":
    unittest.main()
