"""Unit tests for Mini's safety-critical tools (no API key needed)."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import agent


class SandboxTests(unittest.TestCase):
    def setUp(self):
        agent.AUTO_APPROVE = True

    def test_safe_path_inside_workspace(self):
        target = agent._safe_path("notes/today.txt")
        self.assertTrue(str(target).startswith(str(agent.WORKSPACE.resolve())))

    def test_safe_path_blocks_escape(self):
        with self.assertRaises(ValueError):
            agent._safe_path("../escape.txt")

    def test_safe_path_blocks_absolute_escape(self):
        with self.assertRaises(ValueError):
            agent._safe_path("/etc/passwd")

    def test_write_and_read_round_trip(self):
        agent.write_file("test_round_trip.txt", "hello mini")
        self.assertEqual(agent.read_file("test_round_trip.txt"), "hello mini")

    def test_append_file(self):
        agent.write_file("test_append.txt", "a")
        agent.append_file("test_append.txt", "b")
        self.assertEqual(agent.read_file("test_append.txt"), "ab")

    def test_read_missing_file(self):
        self.assertTrue(agent.read_file("does_not_exist_xyz.txt").startswith("No such file"))


class FetchTests(unittest.TestCase):
    def test_fetch_refuses_non_http(self):
        self.assertTrue(agent.fetch_url("file:///etc/passwd").startswith("Refused"))

    def test_fetch_refuses_ftp(self):
        self.assertTrue(agent.fetch_url("ftp://example.com/file").startswith("Refused"))


class MemoryTests(unittest.TestCase):
    def test_remember_and_recall(self):
        agent.remember("Unit test memory entry.")
        self.assertIn("Unit test memory entry.", agent.recall_memory())


class PromptTests(unittest.TestCase):
    def test_system_prompt_loads_instructions(self):
        prompt = agent.load_system_prompt()
        self.assertIn("Mini", prompt)
        self.assertIn("Your tools", prompt)


if __name__ == "__main__":
    unittest.main()


class ReadOnlyTests(unittest.TestCase):
    def setUp(self):
        agent.AUTO_APPROVE = True
        agent.READ_ONLY = True

    def tearDown(self):
        agent.READ_ONLY = False

    def test_read_only_blocks_write(self):
        self.assertTrue(
            agent.write_file("ro.txt", "x").startswith("Refused")
        )

    def test_read_only_blocks_append(self):
        self.assertTrue(
            agent.append_file("ro.txt", "x").startswith("Refused")
        )

    def test_read_only_blocks_remember(self):
        self.assertTrue(agent.remember("nope").startswith("Refused"))

    def test_read_only_blocks_command(self):
        self.assertTrue(agent.run_command("echo hi").startswith("Refused"))


class FetchSafetyTests(unittest.TestCase):
    def test_fetch_refuses_localhost(self):
        self.assertTrue(
            agent.fetch_url("http://localhost:8000/").startswith("Refused")
        )

    def test_fetch_refuses_private_ip(self):
        self.assertTrue(
            agent.fetch_url("http://10.0.0.5/").startswith("Refused")
        )

    def test_fetch_refuses_metadata_ip(self):
        self.assertTrue(
            agent.fetch_url("http://169.254.169.254/").startswith("Refused")
        )


class CommandTests(unittest.TestCase):
    def setUp(self):
        agent.AUTO_APPROVE = True
        agent.READ_ONLY = False

    def test_empty_command_refused(self):
        self.assertTrue(agent.run_command("   ").startswith("Refused"))
