import re
import string
import unittest

from registration_prep import suggest_username, suggest_password


class RegistrationPrepTests(unittest.TestCase):
    def test_username_shape(self):
        name = suggest_username()
        self.assertRegex(name, r"^[A-Za-z]+[0-9]{4}$")
        self.assertLessEqual(len(name), 20)

    def test_password_shape(self):
        password = suggest_password()
        self.assertEqual(len(password), 20)
        self.assertTrue(any(c in string.ascii_lowercase for c in password))
        self.assertTrue(any(c in string.ascii_uppercase for c in password))
        self.assertTrue(any(c in string.digits for c in password))
        self.assertTrue(any(c in "!@#$%&*" for c in password))

    def test_password_no_whitespace(self):
        self.assertIsNone(re.search(r"\s", suggest_password()))


if __name__ == "__main__":
    unittest.main()
