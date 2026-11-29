"""Fast unit tests for the NEXORA core."""
import unittest
from core.engine import CommandEngine
from core.parser import (CommandParseError, clear_parser_cache, parse_command, parser_cache_info)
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


class StressTests(unittest.TestCase):
    def test_ten_thousand_command_executions(self):
        engine = CommandEngine(on_error=lambda message: None)
        calls = [0]
        def handler(args):
            calls[0] += 1
            return 0
        engine.register("run", handler)
        for _ in range(10_000):
            self.assertEqual(engine.execute("run"), 0)
        self.assertEqual(calls[0], 10_000)

    def test_many_invalid_commands_are_contained(self):
        errors = []
        engine = CommandEngine(on_error=errors.append)
        for index in range(100):
            self.assertEqual(engine.execute(f"missing-{index}"), 127)
        self.assertEqual(len(errors), 100)

    def test_many_malformed_lines_are_contained(self):
        errors = []
        engine = CommandEngine(on_error=errors.append)
        for _ in range(100):
            self.assertEqual(engine.execute('echo "unfinished'), 2)
        self.assertEqual(len(errors), 100)

    def test_large_registry_stays_consistent(self):
        registry = CommandRegistry()
        for index in range(500):
            registry.register(Command(f"cmd{index}", lambda args: 0))
        self.assertEqual(len(registry.names()), 500)
        self.assertEqual(registry.names(), tuple(sorted(registry.names())))
        self.assertIsNotNone(registry.get("cmd499"))

    def test_repeated_execution_does_not_add_commands(self):
        engine = CommandEngine(on_error=lambda message: None)
        engine.register("run", lambda args: 0)
        before = engine.registry.names()
        for _ in range(2_000):
            engine.execute("run")
        self.assertEqual(engine.registry.names(), before)


class ParserCacheTests(unittest.TestCase):
    def setUp(self):
        clear_parser_cache()

    def test_repeated_line_uses_cache(self):
        parse_command("echo cached")
        parse_command("echo cached")
        info = parser_cache_info()
        self.assertEqual(info.hits, 1)
        self.assertEqual(info.misses, 1)

    def test_returned_arguments_cannot_mutate_cache(self):
        first = parse_command("echo safe")
        first.append("changed")
        self.assertEqual(parse_command("echo safe"), ["echo", "safe"])

    def test_cache_is_bounded(self):
        for index in range(1_100):
            parse_command(f"echo item-{index}")
        info = parser_cache_info()
        self.assertLessEqual(info.currsize, info.maxsize)
