import unittest

from studio.scripts.naming import place_name, sanitize


class NamingTests(unittest.TestCase):
    def test_labels(self):
        name = "Don't Play With Me"
        self.assertEqual(place_name(name, "preview", ".rbxl"), "Don't Play With Me - Playtest.rbxl")
        self.assertEqual(place_name(name, "qa", ".rbxlx"), "Don't Play With Me - QA.rbxlx")

    def test_portable_name(self):
        self.assertEqual(sanitize('..\\My:  Game/../Test. '), 'My Game .. Test')
        for reserved in ("nul", "CoN.foo", "COM1", "LPT²", "aux .txt"):
            self.assertTrue(sanitize(reserved).startswith("_"))
        self.assertEqual(sanitize("Cafe\u0301"), "Café")
        self.assertLessEqual(len(sanitize("🌞" * 120).encode()), 96)
        for value in ("..", ":", "\x00", "", None):
            with self.assertRaises(ValueError):
                sanitize(value)

    def test_refuse_untrusted_slots(self):
        for mode, ext in [("qa", "../../foo"), ("preview", ".lua"), ("../", ".rbxl")]:
            with self.assertRaises(ValueError):
                place_name("Project", mode, ext)
