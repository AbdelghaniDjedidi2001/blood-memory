"""End-to-end tests: run the built blood-memory program the way an AI app does.

Usage:
    blood build -o blood-memory && python3 tests/e2e.py ./blood-memory

Only Python's standard library is used. Every test gets its own temporary HOME and runs without
BLOOD_MEMORY_DB, so it never opens your real notes. Every wait has a time limit, so a stuck server
fails the test instead of hanging.
"""

import json
import os
import queue
import signal
import stat
import subprocess
import sys
import tempfile
import threading
import unittest

BINARY = None  # set from the command line in main()
WAIT_SECONDS = 10
PROTOCOL = "2025-11-25"


class Server:
    """One running blood-memory program, spoken to over stdin and stdout."""

    def __init__(self, home):
        env = {k: v for k, v in os.environ.items() if k != "BLOOD_MEMORY_DB"}
        env["HOME"] = home
        self.proc = subprocess.Popen(
            [BINARY],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=env,
        )
        self.lines = queue.Queue()
        self.stderr = []
        self.next_id = 1
        self.readers = [
            threading.Thread(target=self._read_stdout, daemon=True),
            threading.Thread(target=self._read_stderr, daemon=True),
        ]
        for reader in self.readers:
            reader.start()

    def _read_stdout(self):
        for line in self.proc.stdout:
            self.lines.put(line.decode("utf-8"))
        self.lines.put(None)  # end of stdout

    def _read_stderr(self):
        for line in self.proc.stderr:
            self.stderr.append(line.decode("utf-8", "replace"))

    def send_raw(self, text):
        self.proc.stdin.write(text.encode("utf-8") + b"\n")
        self.proc.stdin.flush()

    def send(self, message):
        self.send_raw(json.dumps(message, ensure_ascii=False))

    def read(self):
        """The next message from the server. Fails if none comes in time."""
        try:
            line = self.lines.get(timeout=WAIT_SECONDS)
        except queue.Empty:
            raise AssertionError(f"no reply within {WAIT_SECONDS} seconds") from None
        if line is None:
            raise AssertionError(f"the server closed stdout; stderr: {''.join(self.stderr)!r}")
        return json.loads(line)

    def request(self, method, params=None):
        """Sends a request and returns its whole reply."""
        request_id = self.next_id
        self.next_id += 1
        message = {"jsonrpc": "2.0", "id": request_id, "method": method}
        if params is not None:
            message["params"] = params
        self.send(message)
        reply = self.read()
        assert reply.get("id") == request_id, f"reply to the wrong request: {reply}"
        return reply

    def notify(self, method):
        self.send({"jsonrpc": "2.0", "method": method})

    def connect(self):
        reply = self.request(
            "initialize",
            {
                "protocolVersion": PROTOCOL,
                "capabilities": {},
                "clientInfo": {"name": "e2e", "version": "0"},
            },
        )
        self.notify("notifications/initialized")
        return reply["result"]

    def call(self, tool, arguments):
        """Calls a tool and returns its result: `content` and maybe `isError`."""
        reply = self.request("tools/call", {"name": tool, "arguments": arguments})
        assert "result" in reply, f"{tool} gave no result: {reply}"
        return reply["result"]

    def call_text(self, tool, arguments):
        """Calls a tool that must succeed and returns its text."""
        result = self.call(tool, arguments)
        assert not result.get("isError"), f"{tool} failed: {result}"
        return text_of(result)

    def close(self):
        """Closes stdin, the way an AI app disconnects, and returns the exit code."""
        self.proc.stdin.close()
        try:
            code = self.proc.wait(timeout=WAIT_SECONDS)
        except subprocess.TimeoutExpired:
            self.proc.kill()
            raise AssertionError("the server did not stop after stdin closed") from None
        for reader in self.readers:
            reader.join(timeout=WAIT_SECONDS)
        return code

    def leftover_stdout(self):
        """Messages written after the last one read."""
        extra = []
        while True:
            try:
                line = self.lines.get_nowait()
            except queue.Empty:
                return extra
            if line is not None:
                extra.append(line)

    def kill(self):
        """Stops the program at once with SIGKILL, as a crash or power cut would."""
        self.proc.send_signal(signal.SIGKILL)
        self.proc.wait(timeout=WAIT_SECONDS)

    def stop(self):
        if self.proc.poll() is None:
            self.proc.kill()
            self.proc.wait(timeout=WAIT_SECONDS)
        for stream in (self.proc.stdin, self.proc.stdout, self.proc.stderr):
            if not stream.closed:
                stream.close()


def text_of(result):
    return result["content"][0]["text"]


def memory_id(saved_text):
    """The id in `Saved as memory 7.`"""
    prefix = "Saved as memory "
    assert saved_text.startswith(prefix), saved_text
    return int(saved_text[len(prefix):].split(".")[0])


class ServerTest(unittest.TestCase):
    """Gives each test a temporary HOME and stops its servers afterwards."""

    def setUp(self):
        home = tempfile.TemporaryDirectory(prefix="blood-memory-e2e-")
        self.addCleanup(home.cleanup)
        self.home = home.name
        self.servers = []

    def tearDown(self):
        for server in self.servers:
            server.stop()

    def start(self):
        server = Server(self.home)
        self.servers.append(server)
        return server


class ConversationTest(ServerTest):
    def test_whole_conversation(self):
        server = self.start()
        info = server.connect()
        self.assertEqual(info["serverInfo"]["name"], "blood-memory")

        tools = server.request("tools/list")["result"]["tools"]
        self.assertEqual(
            sorted(tool["name"] for tool in tools),
            ["forget", "list_memories", "recall", "remember", "update_memory"],
        )

        saved = server.call_text(
            "remember",
            {"title": "Réunion fournisseur", "body": "Le café est livré chaque lundi", "project": "shop"},
        )
        first = memory_id(saved)
        second = memory_id(server.call_text("remember", {"title": "Opening hours", "body": "Nine to five"}))

        found = server.call_text("recall", {"query": "reunion"})
        self.assertTrue(found.startswith(f"#{first} Réunion fournisseur (note, project shop, updated "), found)
        self.assertIn("Le café est livré chaque lundi", found)

        updated = server.call_text(
            "update_memory", {"id": first, "title": "Réunion fournisseur", "body": "Le café arrive le mardi"}
        )
        self.assertTrue(updated.startswith(f"Updated memory {first}."), updated)

        listed = server.call_text("list_memories", {})
        self.assertIn(f"#{first} Réunion fournisseur", listed)
        self.assertIn(f"#{second} Opening hours", listed)
        self.assertIn("Le café arrive le mardi", listed)

        self.assertEqual(server.call_text("forget", {"id": first}), f"Forgot memory {first}.")
        self.assertEqual(server.call_text("recall", {"query": "reunion"}), "No memories found.")

        self.assertEqual(server.close(), 0)
        self.assertEqual(server.leftover_stdout(), [])
        self.assertEqual(server.stderr, [])


class BadMessageTest(ServerTest):
    """After each bad message, the server must still answer a normal request."""

    def setUp(self):
        super().setUp()
        self.server = self.start()
        self.server.connect()

    def assert_still_answers(self):
        self.assertEqual(self.server.call_text("list_memories", {"limit": 1}), "No memories found.")

    def test_broken_json(self):
        self.server.send_raw("{broken")
        reply = self.server.read()
        self.assertEqual(reply["error"]["code"], -32700, reply)
        self.assert_still_answers()

    def test_unknown_tool(self):
        reply = self.server.request("tools/call", {"name": "delete_everything", "arguments": {}})
        self.assertEqual(reply["error"]["code"], -32602, reply)
        self.assert_still_answers()

    def test_missing_argument(self):
        result = self.server.call("remember", {"title": "No body"})
        self.assertTrue(result.get("isError"), result)
        self.assertIn("body", text_of(result))
        self.assert_still_answers()

    def test_limit_too_high(self):
        result = self.server.call("recall", {"query": "anything", "limit": 999})
        self.assertTrue(result.get("isError"), result)
        self.assertEqual(text_of(result), "limit is 999, it must be from 1 to 50")
        self.assert_still_answers()

    def test_search_with_symbols(self):
        self.assertEqual(self.server.call_text("recall", {"query": 'it\'s 100% "done"'}), "No memories found.")
        self.server.call_text("remember", {"title": "Status", "body": 'The launch is 100% "done"'})
        self.assertIn("The launch is 100%", self.server.call_text("recall", {"query": '100% "done"'}))
        self.assertTrue(self.server.call_text("list_memories", {"limit": 1}).startswith("#1 Status"))


class CrashTest(ServerTest):
    def test_saved_memory_survives_a_crash(self):
        server = self.start()
        server.connect()
        saved = server.call_text("remember", {"title": "Crash proof", "body": "Saved before the power cut"})
        server.kill()  # right after the reply: a reported save must already be on disk
        self.assertEqual(server.proc.returncode, -signal.SIGKILL)

        restarted = self.start()
        restarted.connect()
        found = restarted.call_text("recall", {"query": "power cut"})
        self.assertTrue(found.startswith(f"#{memory_id(saved)} Crash proof"), found)
        self.assertEqual(restarted.close(), 0)

    def test_memory_folder_is_private(self):
        server = self.start()
        server.connect()
        server.call_text("remember", {"title": "Private", "body": "Only my user can open the folder"})
        self.assertEqual(server.close(), 0)
        folder = os.path.join(self.home, ".blood-memory")
        self.assertEqual(stat.S_IMODE(os.stat(folder).st_mode), 0o700)
        self.assertTrue(os.path.exists(os.path.join(folder, "memory.db")))


class SharingTest(ServerTest):
    def test_two_apps_share_one_memory(self):
        desktop = self.start()
        code = self.start()
        desktop.connect()
        code.connect()
        for i in range(20):
            desktop.call_text("remember", {"title": f"Desktop {i}", "body": f"desktopnote{i} from Claude Desktop"})
            code.call_text("remember", {"title": f"Code {i}", "body": f"codenote{i} from Claude Code"})

        self.assertIn("#40 Code 19", desktop.call_text("recall", {"query": "codenote19"}))
        self.assertIn("#39 Desktop 19", code.call_text("recall", {"query": "desktopnote19"}))
        self.assertEqual(len(code.call_text("list_memories", {"limit": 50}).split("\n\n")), 40)
        self.assertEqual(desktop.close(), 0)
        self.assertEqual(code.close(), 0)
        self.assertEqual(desktop.stderr + code.stderr, [])


def main():
    global BINARY
    if len(sys.argv) < 2:
        sys.exit("usage: python3 tests/e2e.py PATH_TO_BLOOD_MEMORY [unittest options]")
    BINARY = os.path.abspath(sys.argv[1])
    if not os.access(BINARY, os.X_OK):
        sys.exit(f"not an executable program: {BINARY}")
    unittest.main(argv=[sys.argv[0]] + sys.argv[2:], verbosity=2)


if __name__ == "__main__":
    main()
