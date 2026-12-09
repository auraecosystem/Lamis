import tempfile
import unittest
from pathlib import Path

from lamis.memory import SQLiteMemoryStore


class SQLiteMemoryStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database = Path(self.temp_dir.name) / "memory.sqlite3"
        self.store = SQLiteMemoryStore(self.database)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_persists_messages_across_instances(self):
        self.store.append("robot-a", "user", "Hello")
        self.store.append("robot-a", "assistant", "Hi there")
        reopened = SQLiteMemoryStore(self.database)
        context = reopened.get_context("robot-a")
        self.assertEqual([item["content"] for item in context], ["Hello", "Hi there"])

    def test_context_is_bounded_and_keeps_chronological_order(self):
        for index in range(5):
            self.store.append("session", "user", str(index))
        context = self.store.get_context("session", limit=2)
        self.assertEqual([item["content"] for item in context], ["3", "4"])

    def test_sessions_are_isolated(self):
        self.store.append("one", "user", "private to one")
        self.assertEqual(self.store.get_context("two"), [])

    def test_rejects_invalid_roles_and_oversized_content(self):
        with self.assertRaises(ValueError):
            self.store.append("session", "tool", "not an allowed role")
        with self.assertRaises(ValueError):
            self.store.append("session", "user", "x" * 32_001)

    def test_clear_removes_only_requested_session(self):
        self.store.append("one", "user", "first")
        self.store.append("two", "user", "second")
        self.store.clear("one")
        self.assertEqual(self.store.get_context("one"), [])
        self.assertEqual(len(self.store.get_context("two")), 1)

    def test_database_file_permissions_are_restricted(self):
        if hasattr(self.database.stat(), "st_mode"):
            self.assertEqual(self.database.stat().st_mode & 0o777, 0o600)


if __name__ == "__main__":
    unittest.main()
