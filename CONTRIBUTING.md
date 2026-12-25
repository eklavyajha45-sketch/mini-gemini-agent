# Contributing to Mini

Thanks for helping improve Mini. This project is maintained by
**Eklavya Jha** (primary maintainer).

## Ground rules

- Keep Mini small, safe, and usable on modest hardware with a free-tier
  Gemini API key. No heavy dependencies.
- Safety first: file access must stay sandboxed to `agent_workspace/`,
  commands must stay approval-gated, and API keys must only ever come
  from environment variables.
- Never commit API keys, personal memory files, or anything from
  `agent_workspace/`.

## Making a change

1. Fork the repository and create a branch.
2. Make your change in `agent.py` (or docs).
3. Run the checks before opening a pull request:

   ```bash
   python agent.py --self-test
   python -m unittest discover -s tests -v
   ```

4. Open a pull request describing what changed, why, and how you tested
   it. Small, focused PRs are reviewed fastest.

## Reporting bugs

Open an issue with: your OS, Python version, the exact command you ran,
what you expected, and what happened. Remove any API keys or personal
data from logs before posting.

## Ideas and features

Open an issue first for larger features so we can agree on scope.
Good first contributions: better error messages, more tests, docs,
examples, and additional safe tools.
