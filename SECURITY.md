# Security Policy

Mini runs locally and can write files and run commands, so security
reports are taken seriously.

## Design protections

- **Sandboxed files:** all file tools resolve paths inside
  `agent_workspace/` and refuse anything outside it.
- **Approval gate:** file writes and local commands ask the user
  `Allow? [y/N]` first, unless the user explicitly starts Mini with
  `--yes`.
- **No shell:** commands are executed without a shell.
- **Keys from environment only:** the Gemini API key is read from
  `GEMINI_API_KEY` / `GOOGLE_API_KEY` and is never stored in code or
  in the workspace.
- **Web fetch limits:** only `http://` / `https://` URLs, with response
  size and timeout limits. Localhost, `.local`, and private, loopback,
  link-local, reserved, multicast, and unspecified IP addresses are
  refused, including cloud metadata addresses.
- **Read-only mode:** `--read-only` disables file writes, memory
  saves, and commands for the whole session.

## Reporting a vulnerability

Please do not open a public issue for a security problem. Instead,
contact the maintainer privately through GitHub (profile:
https://github.com/eklavyajha45-sketch) with a description, steps to
reproduce, and the impact. You will get an acknowledgement as soon as
possible, and fixes will be released with credit to the reporter
unless you prefer to stay anonymous.

## Supported versions

The latest release on the `main` branch is supported with security
fixes.
