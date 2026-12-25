# Mini Roadmap

Mini's goal: a personal AI agent anyone can run on modest hardware
with a free-tier API key — safe by default, small enough to read in
one sitting.

## Done (v0.2.0)
- [x] Sandboxed file tools, memory, web fetch, approval-gated commands
- [x] Offline self-test, unit tests, CI
- [x] Example tasks gallery in the README (`EXAMPLES.md`)
- [ ] Clearer first-run setup messages on Windows/macOS/Linux
- [x] Read-only mode (`--read-only`) that disables writes,
      memory saves, and commands entirely
- [x] Fetch safety: localhost and private/reserved IPs refused
- [x] More unit tests around sandbox, fetch safety, and read-only
      mode (18 unit tests, 12 self-test checks)

## Next (v0.3)
- [ ] Config file for model, workspace path, and instruction file
- [ ] Session history export (Markdown)

## Later
- [ ] Plugin tools loaded from a local `tools/` folder
- [ ] Support for additional model providers behind the same tool layer
- [ ] Packaged install (`pip install mini-gemini-agent`)

Ideas are welcome as GitHub issues. The maintainer reviews and
prioritises based on safety, simplicity, and real user need.
