"""Fast unit tests for the NEXORA core."""
import unittest
from core.engine import CommandEngine
from core.parser import CommandParseError, parse_command
from core.registry import Command, CommandRegistry

class ParserTests(unittest.TestCase):
    def test_quotes_and_spaces(self):
        self.assertEqual(parse_command('echo "hello world"'), ["echo", "hello world"])
    def test_empty_line(self):
        self.assertEqual(parse_command("  "), [])
    def test_unclosed_quote(self):
        with self.assertRaises(CommandParseError):
            parse_command('echo "unfinished')

class RegistryTests(unittest.TestCase):
    def test_register_and_lookup(self):
        registry = CommandRegistry()
        item = Command("hello", lambda args: 0, "test")
        registry.register(item)
        self.assertIs(registry.get("hello"), item)
    def test_duplicate_rejected(self):
        registry = CommandRegistry()
        registry.register(Command("hello", lambda args: 0))
        with self.assertRaises(ValueError):
            registry.register(Command("hello", lambda args: 0))

class EngineTests(unittest.TestCase):
    def test_dispatch(self):
        engine = CommandEngine(on_error=lambda message: None)
        seen = []
        engine.register("echo", lambda args: seen.extend(args))
        self.assertEqual(engine.execute('echo "hello there"'), 0)
        self.assertEqual(seen, ["hello there"])
    def test_unknown_command(self):
        engine = CommandEngine(on_error=lambda message: None)
        self.assertEqual(engine.execute("missing"), 127)
    def test_handler_error_is_contained(self):
        engine = CommandEngine(on_error=lambda message: None)
        engine.register("broken", lambda args: 1 / 0)
        self.assertEqual(engine.execute("broken"), 1)

if __name__ == "__main__":
    unittest.main()
