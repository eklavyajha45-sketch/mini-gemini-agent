# Mini Roadmap

Mini's goal: a personal AI agent anyone can run on modest hardware
with a free-tier API key — safe by default, small enough to read in
one sitting.

## Now (v0.1.x)
- [x] Sandboxed file tools, memory, web fetch, approval-gated commands
- [x] Offline self-test, unit tests, CI
- [ ] Example tasks gallery in the README
- [ ] Clearer first-run setup messages on Windows/macOS/Linux

## Next (v0.2)
- [ ] Session history export (Markdown)
- [ ] Optional read-only mode (`--read-only`) that disables writes
      and commands entirely
- [ ] Config file for model, workspace path, and instruction file
- [ ] More unit tests around sandbox and fetch limits

## Later
- [ ] Plugin tools loaded from a local `tools/` folder
- [ ] Support for additional model providers behind the same tool layer
- [ ] Packaged install (`pip install mini-gemini-agent`)

Ideas are welcome as GitHub issues. The maintainer reviews and
prioritises based on safety, simplicity, and real user need.
