# Changelog

All notable changes to Mini are documented here.

## [0.2.0] - 2026-12-25

### Added
- Read-only mode (`--read-only`): disables file writes, memory saves,
  and local commands; the system prompt tells the model it is on.
- `--version` flag.
- `EXAMPLES.md` with copy-paste tasks for students and creators.
- `.env.example` showing the expected environment variables.
- GitHub issue templates and a pull-request template.

### Security
- Web fetch now refuses localhost, `.local`, and private, loopback,
  link-local, reserved, multicast, and unspecified IP addresses
  (including cloud metadata addresses).
- Empty commands are refused before the approval prompt.

### Tests
- Self-test expanded from 8 to 12 checks.
- Unit tests expanded from 10 to 18, covering read-only mode,
  fetch safety, and empty commands.

## [0.1.0] - 2026-12-25

### Added
- Initial public release of Mini, a tool-using personal AI agent
  powered by the Gemini API.
- Sandboxed file tools (list, read, write, append) limited to
  `agent_workspace/`.
- Long-term memory saved to `agent_workspace/memory.md`.
- Web page fetching as readable text (http/https only).
- Approval-gated local command execution (no shell).
- Interactive chat and one-shot task modes.
- Offline self-test (`python agent.py --self-test`, 8 checks).
- Unit tests and GitHub Actions CI.
- MIT license, contributing guide, and security policy.
