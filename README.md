# Mini — Gemini Personal Agent

[![CI](https://github.com/eklavyajha45-sketch/mini-gemini-agent/actions/workflows/ci.yml/badge.svg)](https://github.com/eklavyajha45-sketch/mini-gemini-agent/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Mini is a small, tool-using personal AI agent powered by the Gemini API,
built and maintained by **Eklavya Jha**.

It is not just a prompt: Mini can work with files, remember facts between
sessions, read web pages, and run local commands with your approval.

## Features

- **Sandboxed file tools** — list, read, write, and append files inside
  `./agent_workspace` only; paths outside the workspace are refused.
- **Long-term memory** — durable facts are saved to
  `agent_workspace/memory.md` and recalled in later sessions.
- **Web fetch** — reads public web pages as plain text (http/https only).
- **Approval-gated commands** — local commands and file writes ask
  `Allow? [y/N]` first, unless you start Mini with `--yes`.
- **Offline self-test** — verify the tools without an API key
  (12 checks, no network, no key).
- **Read-only mode** — `--read-only` disables file writes, memory
  saves, and commands entirely, for safe look-around sessions.
- **Fetch safety** — web fetch refuses localhost, private, and
  reserved IP addresses, not just non-http URLs.

## Setup

1. Get a free Gemini API key from Google AI Studio:
   https://aistudio.google.com/apikey
2. Install the dependency:

   ```bat
   py -m pip install -r requirements.txt
   ```

3. Set your key (never commit a real key to GitHub):

   ```bat
   setx GEMINI_API_KEY "paste-your-key-here"
   ```

   On Mac/Linux: `export GEMINI_API_KEY="paste-your-key-here"`

4. Verify offline, then run:

   ```bat
   py agent.py --self-test
   py agent.py
   py agent.py "Research 5 design ideas and save them to ideas.md"
   ```

## Example tasks

```bat
py agent.py "Research 5 vintage basketball design ideas and save them to ideas.md"
py agent.py "Read notes.md and turn it into a clean summary in summary.md"
py agent.py --read-only "Fetch https://example.com and summarise it. Do not save anything."
py agent.py --version
```

More copy-paste examples for students and independent creators are in
[EXAMPLES.md](EXAMPLES.md).

## Configuration

- Default model can be changed with `--model` or the `GEMINI_MODEL`
  environment variable.
- Agent behaviour is defined in `GEMINI_INSTRUCTIONS.txt` — edit it to
  make Mini yours.
- Everything Mini creates stays in `agent_workspace/`, which is
  git-ignored so your memory and files never get published.

## Safety

- File access is sandboxed to the workspace folder.
- Commands run without a shell and only after approval.
- `--read-only` turns off writes, memory saves, and commands.
- Web fetch refuses localhost and private/reserved addresses.
- Your API key is read from the environment, never stored in code.

## License

MIT — see [LICENSE](LICENSE).
