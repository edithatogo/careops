"""Reject archive URLs containing user information before model access."""
import unittest
from urllib.parse import urlunsplit

from scripts.prepare_crossref_award_model import prepare


class CrossrefArchiveUrlTests(unittest.TestCase):
    def test_even_empty_userinfo_is_refused_before_preimage_access(self):
        for userinfo in ("", ":test", "user"):
            url = urlunsplit(("https", userinfo + "@example.sharepoint.com",
                              "/Documents/award-crosswalk-fixture", "", ""))
            with self.subTest(userinfo=userinfo), self.assertRaisesRegex(ValueError, "Exact retained crosswalk"):
                prepare({}, url, "fixture", "unused")


if __name__ == "__main__":
    unittest.main()
