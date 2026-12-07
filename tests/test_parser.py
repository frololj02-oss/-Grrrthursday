"""Unit tests for Variant 33 configuration language parser."""

import unittest
from src.parser import ConfigError, parse_config


class TestConfigParser(unittest.TestCase):
    """Test cases covering all constructs of the config language."""

    def test_hex_numbers(self) -> None:
        """Test parsing lowercase and uppercase hexadecimal numbers."""
        text = "{ a = 0x10, b = 0XFF, c = 0x0, }"
        expected = {"a": 16, "b": 255, "c": 0}
        self.assertEqual(parse_config(text), expected)

    def test_strings(self) -> None:
        """Test parsing single-line and multiline strings."""
        text = "{ msg = [[Hello, World!]], empty = [[]], }"
        expected = {"msg": "Hello, World!", "empty": ""}
        self.assertEqual(parse_config(text), expected)

    def test_multiline_comments(self) -> None:
        """Test ignoring multiline (* ... *) comments."""
        text = (
            "(* Header\ncomment *)\n"
            "{ key = (* inline *) 0xA, }\n"
            "(* Footer *)"
        )
        self.assertEqual(parse_config(text), {"key": 10})

    def test_nested_dictionaries(self) -> None:
        """Test arbitrarily nested dictionaries."""
        text = (
            "{\n"
            "  outer = {\n"
            "    inner = { val = 0x2A, name = [[Deep]], },\n"
            "  },\n"
            "}"
        )
        expected = {"outer": {"inner": {"val": 42, "name": "Deep"}}}
        self.assertEqual(parse_config(text), expected)

    def test_constants_and_references(self) -> None:
        """Test constant declarations and evaluation."""
        text = (
            "(def port 0x1F90)\n"
            "(def host [[localhost]])\n"
            "(def base { host = $host$, port = $port$, })\n"
            "{ server = $base$, }\n"
        )
        expected = {"server": {"host": "localhost", "port": 8080}}
        self.assertEqual(parse_config(text), expected)

    def test_undefined_constant_error(self) -> None:
        """Test raising ConfigError on undefined constant."""
        text = "{ val = $unknown$, }"
        with self.assertRaises(ConfigError):
            parse_config(text)

    def test_syntax_error_invalid_number(self) -> None:
        """Test raising ConfigError on decimal number."""
        text = "{ val = 123, }"
        with self.assertRaises(ConfigError):
            parse_config(text)

    def test_syntax_error_unclosed_dict(self) -> None:
        """Test raising ConfigError on unclosed dictionary."""
        text = "{ val = 0x1,"
        with self.assertRaises(ConfigError):
            parse_config(text)


if __name__ == "__main__":
    unittest.main()