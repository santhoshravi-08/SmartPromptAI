import unittest

from src.database.session import is_valid_session_id, new_session_id

GOOD = "0123456789abcdef0123456789abcdef"


class TestSessionId(unittest.TestCase):

    def test_new_id_is_valid(self):
        self.assertTrue(is_valid_session_id(new_session_id()))

    def test_new_ids_are_different(self):
        self.assertNotEqual(new_session_id(), new_session_id())

    def test_known_good_id_is_valid(self):
        self.assertTrue(is_valid_session_id(GOOD))

    def test_uppercase_is_rejected(self):
        self.assertFalse(is_valid_session_id(GOOD.upper()))

    def test_too_short_is_rejected(self):
        self.assertFalse(is_valid_session_id(GOOD[:-1]))

    def test_too_long_is_rejected(self):
        self.assertFalse(is_valid_session_id(GOOD + "a"))

    def test_non_hex_is_rejected(self):
        self.assertFalse(is_valid_session_id("g" * 32))

    def test_trailing_newline_is_rejected(self):
        self.assertFalse(is_valid_session_id(GOOD + "\n"))

    def test_empty_is_rejected(self):
        self.assertFalse(is_valid_session_id(""))

    def test_non_string_is_rejected(self):
        for bad in (None, 123, True, ["a" * 32]):
            with self.subTest(bad=bad):
                self.assertFalse(is_valid_session_id(bad))


if __name__ == "__main__":
    unittest.main()