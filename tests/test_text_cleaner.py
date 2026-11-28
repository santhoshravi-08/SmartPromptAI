
import unittest

from src.preprocessing.text_cleaner import clean_text


class TestTextCleaner(unittest.TestCase):

    def test_normal_text(self):
        result = clean_text("Learn Python")
        self.assertEqual(result, "Learn Python")

    def test_extra_spaces(self):
        result = clean_text("  Learn    Python  ")
        self.assertEqual(result, "Learn Python")

    def test_empty_input(self):
        with self.assertRaises(ValueError):
            clean_text("   ")

    def test_invalid_number(self):
        with self.assertRaises(TypeError):
            clean_text(12345)

    def test_none_input(self):
        with self.assertRaises(TypeError):
            clean_text(None)

    
    def test_tabs_and_newlines(self):
        result = clean_text("Learn\tPython\nProgramming")
        self.assertEqual(result, "Learn Python Programming")

    def test_special_characters(self):
        result = clean_text("Explain Python!!!")
        self.assertEqual(result, "Explain Python!!!")

    def test_unicode_and_emoji(self):
        result = clean_text("Learn Python 😊")
        self.assertEqual(result, "Learn Python 😊")

    
    def test_maximum_length(self):
        prompt = "A" * 10000
        result = clean_text(prompt)
        self.assertEqual(len(result), 10000)

    def test_exceeds_maximum_length(self):
        prompt = "A" * 10001

        with self.assertRaises(ValueError):
            clean_text(prompt)



if __name__ == "__main__":
    unittest.main()
