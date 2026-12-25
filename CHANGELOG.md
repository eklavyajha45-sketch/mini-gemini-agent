# Changelog

All notable changes to Mini are documented here.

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
