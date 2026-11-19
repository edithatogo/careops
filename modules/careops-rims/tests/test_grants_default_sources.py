"""The source-only defaults never treat missing private evidence as authority."""
import unittest

from scripts.grants_arc_api import fetch_award_page, fetch_award_snapshot
from scripts.grants_qld_qgip_api import fetch_review_queue


class UnqualifiedDefaultTests(unittest.TestCase):
    def test_default_adapters_refuse_before_network(self):
        for fetch in (fetch_award_page, fetch_award_snapshot, fetch_review_queue):
            with self.subTest(adapter=fetch.__name__), self.assertRaisesRegex(ValueError, "source_disabled"):
                fetch(opener=lambda *_args, **_kwargs: self.fail("network called"))


if __name__ == "__main__":
    unittest.main()
