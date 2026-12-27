"""Run from the repo root: python3 -m unittest discover -s native"""
import json
import unittest

import capabilities as c


class CapabilitiesTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((c.HERE / "capabilities.json").read_text(encoding="utf-8"))

    def test_readme_matches_the_data(self):
        readme = c.README.read_text(encoding="utf-8")
        self.assertEqual(c.updated(readme, c.render(self.data)), readme)

    def test_a_changed_state_changes_the_table(self):
        before = c.render(self.data)
        self.data["features"][3]["state"] = "NATIVE"
        self.assertNotEqual(c.render(self.data), before)

    def test_bad_rows_are_refused(self):
        for key, value in (("proof", ""), ("job", "a | b"), ("since", "soon"), ("state", "MAYBE")):
            bad = json.loads(json.dumps(self.data))
            bad["features"][0][key] = value
            with self.assertRaises((ValueError, KeyError), msg=key):
                c.render(bad)


if __name__ == "__main__":
    unittest.main()
