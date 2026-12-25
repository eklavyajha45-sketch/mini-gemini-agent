## What changed

## Why

## How I tested it
- [ ] `python agent.py --self-test` passes
- [ ] `python -m unittest discover -s tests -v` passes

## Safety
- [ ] File access stays sandboxed to `agent_workspace/`
- [ ] Commands stay approval-gated and shell-free
- [ ] No API keys, memory files, or personal data included
