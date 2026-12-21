import os
import unittest

from config import Config
from handlers.skins import _placeholders


class SkinReviewTest(unittest.TestCase):
    def test_placeholders_match_the_database(self):
        self.assertEqual(_placeholders(3, "postgres"), ["$1", "$2", "$3"])
        self.assertEqual(_placeholders(2, "sqlite"), ["?", "?"])

    def test_admin_ids_ignore_blank_values(self):
        previous = os.environ.get("CHESS_ADMIN_IDS")
        os.environ["CHESS_ADMIN_IDS"] = " 12, ,34,no "
        try:
            self.assertEqual(Config.admin_ids(), {12, 34})
        finally:
            if previous is None:
                os.environ.pop("CHESS_ADMIN_IDS", None)
            else:
                os.environ["CHESS_ADMIN_IDS"] = previous


if __name__ == "__main__":
    unittest.main()
