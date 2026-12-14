"""Check both user-visible and Sparkle version ordering before publication."""
import unittest
import xml.etree.ElementTree as ET

from verify_release import NS, check_advance


class Versions(unittest.TestCase):
    def setUp(self):
        self.previous = ET.Element("item")
        ET.SubElement(self.previous, NS + "shortVersionString").text = "1.9.9"
        ET.SubElement(self.previous, NS + "version").text = "10909"

    def test_numeric_order(self):
        check_advance(self.previous, "1.10.0", "11000")
        check_advance(self.previous, "2.0.0", "20000")

    def test_public_version_must_increase(self):
        for value in ("1.9.8", "1.9.9", "1.10", "1.10.0-rc"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                check_advance(self.previous, value, "11000")

    def test_build_must_increase(self):
        for value in ("10908", "10909", "invalid"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                check_advance(self.previous, "1.10.0", value)


if __name__ == "__main__":
    unittest.main()
