#!/usr/bin/env python3
"""
Mini - a personal agent, powered by the Gemini API.

A working tool-using agent (not just a prompt):
  - reads / writes / lists files inside ./agent_workspace (sandboxed)
  - remembers durable facts in ./agent_workspace/memory.md
  - fetches and reads web pages as text
  - runs local commands only after asking you first (unless --yes)
  - keeps a multi-turn conversation

Setup (Windows):
  py -m pip install -r requirements.txt
  setx GEMINI_API_KEY "your-key-from-aistudio.google.com"
  (close and reopen the terminal, then:)
  py agent.py
  py agent.py "Research 5 vintage basketball design ideas and save them to ideas.md"

Offline check (no API key needed):
  py agent.py --self-test
"""

from __future__ import annotations

import argparse
import datetime
import html
import ipaddress
import os
import re
import shlex
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
WORKSPACE = BASE_DIR / "agent_workspace"
MEMORY_FILE = WORKSPACE / "memory.md"
INSTRUCTIONS_FILE = BASE_DIR / "GEMINI_INSTRUCTIONS.txt"
DEFAULT_MODEL = os.environ.get("GEMINI_MODEL", "gemini-4-hydrogen")

AUTO_APPROVE = False  # set by --yes
READ_ONLY = False  # set by --read-only
__version__ = "0.2.0"


# --------------------------------------------------------------------------
# Sandbox helpers
# --------------------------------------------------------------------------

def _safe_path(relative_path: str) -> Path:
    """Resolve a path inside the workspace; refuse anything outside it."""
    WORKSPACE.mkdir(parents=True, exist_ok=True)
    target = (WORKSPACE / relative_path).resolve()
    if WORKSPACE.resolve() not in target.parents and target != WORKSPACE.resolve():
        raise ValueError(f"Refused: '{relative_path}' is outside the agent workspace.")
    return target


def _confirm(action: str) -> bool:
    if AUTO_APPROVE:
        return True
    try:
        answer = input(f"\n[Mini wants to {action}] Allow? [y/N] ").strip().lower()
    except EOFError:
        return False
    return answer in {"y", "yes"}


def _read_only_block(action: str) -> str | None:
    """Return a refusal message in read-only mode, else None."""
    if READ_ONLY:
        return (
            f"Refused: Mini is running in read-only mode, so it cannot {action}. "
            "Restart without --read-only if you want changes made."
        )
    return None


# --------------------------------------------------------------------------
# Tools the model can call
# --------------------------------------------------------------------------

def list_files(subfolder: str = ".") -> str:
    """List files in the agent workspace (or a subfolder of it)."""
    folder = _safe_path(subfolder)
    if not folder.exists():
        return f"No such folder: {subfolder}"
    entries = sorted(
        f"{'[dir] ' if p.is_dir() else ''}{p.relative_to(WORKSPACE)}"
        for p in folder.rglob("*")
    )
    return "\n".join(entries) if entries else "(workspace is empty)"


def read_file(path: str) -> str:
    """Read a text file from the agent workspace. Path is relative to it."""
    target = _safe_path(path)
    if not target.is_file():
        return f"No such file: {path}"
    return target.read_text(encoding="utf-8", errors="replace")[:20000]


def write_file(path: str, content: str) -> str:
    """Create or overwrite a text file in the agent workspace.

    Asks the user for approval first unless the agent was started with --yes.
    """
    blocked = _read_only_block("write files")
    if blocked:
        return blocked
    target = _safe_path(path)
    if not _confirm(f"write file '{path}' ({len(content)} characters)"):
        return "The user declined the file write. Do not retry it; ask what to change."
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    return f"Wrote {len(content)} characters to {path}"


def append_file(path: str, content: str) -> str:
    """Append text to a file in the agent workspace (asks for approval first)."""
    blocked = _read_only_block("append to files")
    if blocked:
        return blocked
    target = _safe_path(path)
    if not _confirm(f"append to file '{path}'"):
        return "The user declined the file append. Do not retry it; ask what to change."
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("a", encoding="utf-8") as handle:
        handle.write(content)
    return f"Appended {len(content)} characters to {path}"


def remember(fact: str) -> str:
    """Save a durable fact/preference/decision to long-term memory."""
    blocked = _read_only_block("save to memory")
    if blocked:
        return blocked
    WORKSPACE.mkdir(parents=True, exist_ok=True)
    stamp = datetime.datetime.now().strftime("%Y-%m-%d")
    with MEMORY_FILE.open("a", encoding="utf-8") as handle:
        handle.write(f"- [{stamp}] {fact.strip()}\n")
    return f"Remembered: {fact.strip()}"


def recall_memory() -> str:
    """Read everything saved in long-term memory."""
    if not MEMORY_FILE.is_file():
        return "(memory is empty)"
    return MEMORY_FILE.read_text(encoding="utf-8", errors="replace")[:20000]


def current_datetime() -> str:
    """Get the current local date and time on this computer."""
    return datetime.datetime.now().astimezone().strftime("%A %Y-%m-%d %H:%M %Z")


def fetch_url(url: str) -> str:
    """Fetch a public web page and return its readable text (max ~12000 chars)."""
    if not url.startswith(("http://", "https://")):
        return "Refused: only http/https URLs can be fetched."
    host = (urllib.parse.urlparse(url).hostname or "").lower()
    if host in {"localhost", ""} or host.endswith(".local"):
        return "Refused: local addresses cannot be fetched."
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        address = None
    if address is not None and (
        address.is_private
        or address.is_loopback
        or address.is_link_local
        or address.is_reserved
        or address.is_multicast
        or address.is_unspecified
    ):
        return "Refused: private or reserved addresses cannot be fetched."
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 MiniAgent"})
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            raw = response.read(600000).decode("utf-8", errors="replace")
    except Exception as exc:  # network errors are reported, not hidden
        return f"Fetch failed for {url}: {exc}"
    text = re.sub(r"(?is)<(script|style|noscript).*?</\1>", " ", raw)
    text = re.sub(r"(?s)<[^>]+>", " ", text)
    text = html.unescape(re.sub(r"\s+", " ", text)).strip()
    return text[:12000] or "(page had no readable text)"


def run_command(command: str) -> str:
    """Run a local command (no shell) after the user approves it.

    Use for things like listing a folder, running a script, or checking a
    tool version. Never use it to delete files or install software without
    The user explicitly asking for that exact action.
    """
    blocked = _read_only_block("run commands")
    if blocked:
        return blocked
    if not command.strip():
        return "Refused: empty command."
    if not _confirm(f"run command: {command}"):
        return "The user declined the command. Do not retry it; ask what to change."
    try:
        parts = shlex.split(command, posix=(os.name != "nt"))
        result = subprocess.run(
            parts, capture_output=True, text=True, timeout=60, cwd=WORKSPACE
        )
    except Exception as exc:
        return f"Command failed to start: {exc}"
    output = (result.stdout + result.stderr).strip()
    return f"exit code {result.returncode}\n{output[:8000]}"


TOOLS = [
    list_files,
    read_file,
    write_file,
    append_file,
    remember,
    recall_memory,
    current_datetime,
    fetch_url,
    run_command,
]


# --------------------------------------------------------------------------
# Agent
# --------------------------------------------------------------------------

def load_system_prompt() -> str:
    instructions = ""
    if INSTRUCTIONS_FILE.is_file():
        instructions = INSTRUCTIONS_FILE.read_text(encoding="utf-8")
    memory = recall_memory()
    return (
        instructions
        + "\n\n## Your tools\n"
        "You can call tools to list/read/write/append files in your workspace, "
        "remember and recall facts, get the current date/time, fetch web pages, "
        "and run approved local commands. Use them instead of guessing: read "
        "before you claim, write deliverables to files, remember durable facts "
        "the user shares, and verify results before reporting a task done.\n"
        "\n## Long-term memory so far\n"
        + memory
        + (
            "\n\n## Mode\nRead-only mode is ON: you cannot write files, "
            "save memory, or run commands. Read, fetch, and answer only."
            if READ_ONLY
            else ""
        )
    )


def build_chat(model: str):
    try:
        from google import genai
        from google.genai import types
    except ImportError:
        sys.exit(
            "Missing dependency. Install it first:\n"
            "  py -m pip install -r requirements.txt   (Windows)\n"
            "  python3 -m pip install -r requirements.txt   (Mac/Linux)"
        )
    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        sys.exit(
            "No API key found. Get a free key at https://aistudio.google.com/apikey "
            "then set it:\n"
            '  Windows:  setx GEMINI_API_KEY "your-key"  (reopen terminal after)\n'
            '  Mac/Linux: export GEMINI_API_KEY="your-key"'
        )
    client = genai.Client(api_key=api_key)
    config = types.GenerateContentConfig(
        system_instruction=load_system_prompt(),
        tools=TOOLS,
    )
    return client.chats.create(model=model, config=config)


def self_test() -> int:
    """Offline checks: sandbox, memory, file tools. No API key needed."""
    global AUTO_APPROVE, READ_ONLY
    AUTO_APPROVE = True
    checks = []

    def check(name: str, condition: bool) -> None:
        checks.append((name, condition))
        print(f"{'PASS' if condition else 'FAIL'}  {name}")

    write_file("selftest/note.txt", "hello mini")
    check("write + read file", read_file("selftest/note.txt") == "hello mini")
    append_file("selftest/note.txt", "!")
    check("append file", read_file("selftest/note.txt") == "hello mini!")
    check("list files", "selftest" in list_files())
    try:
        _safe_path("../escape.txt")
        check("sandbox blocks ../ escape", False)
    except ValueError:
        check("sandbox blocks ../ escape", True)
    remember("Self-test ran OK.")
    check("memory remember/recall", "Self-test ran OK." in recall_memory())
    check("datetime tool", len(current_datetime()) > 10)
    check("fetch refuses non-http", fetch_url("file:///etc/passwd").startswith("Refused"))
    check("system prompt loads", "Mini" in load_system_prompt())
    check(
        "fetch refuses localhost",
        fetch_url("http://localhost:8000/").startswith("Refused"),
    )
    check(
        "fetch refuses private IP",
        fetch_url("http://192.168.1.1/").startswith("Refused"),
    )
    READ_ONLY = True
    check(
        "read-only blocks writes",
        write_file("selftest/ro.txt", "x").startswith("Refused"),
    )
    check(
        "read-only blocks commands",
        run_command("echo hi").startswith("Refused"),
    )
    READ_ONLY = False

    failed = [name for name, ok in checks if not ok]
    print(f"\n{len(checks) - len(failed)}/{len(checks)} checks passed.")
    return 1 if failed else 0


def main() -> int:
    global AUTO_APPROVE, READ_ONLY
    parser = argparse.ArgumentParser(description="Mini - a Gemini-powered personal agent")
    parser.add_argument("task", nargs="*", help="One-shot task. Omit for interactive chat.")
    parser.add_argument("--model", default=DEFAULT_MODEL, help=f"Gemini model (default {DEFAULT_MODEL})")
    parser.add_argument("--yes", action="store_true", help="Auto-approve file writes and commands")
    parser.add_argument("--self-test", action="store_true", help="Run offline tool checks and exit")
    parser.add_argument(
        "--read-only",
        action="store_true",
        help="Disable file writes, memory saves, and commands",
    )
    parser.add_argument(
        "--version", action="version", version=f"Mini {__version__}"
    )
    args = parser.parse_args()

    AUTO_APPROVE = args.yes
    READ_ONLY = args.read_only
    if args.self_test:
        return self_test()

    chat = build_chat(args.model)
    mode = "read-only" if READ_ONLY else "read/write with approval"
    print(f"Mini {__version__} is ready (model: {args.model}, mode: {mode}). Workspace: {WORKSPACE}")

    if args.task:
        response = chat.send_message(" ".join(args.task))
        print("\n" + (response.text or "(no text returned)"))
        return 0

    print("Type a task and press Enter. 'exit' quits.\n")
    while True:
        try:
            message = input("You > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye.")
            return 0
        if message.lower() in {"exit", "quit"}:
            print("Bye.")
            return 0
        if not message:
            continue
        try:
            response = chat.send_message(message)
            print("\nMini > " + (response.text or "(no text returned)") + "\n")
        except Exception as exc:
            print(f"\nMini > Error: {exc}\n")


if __name__ == "__main__":
    raise SystemExit(main())
