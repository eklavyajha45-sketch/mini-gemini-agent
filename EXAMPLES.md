# Mini — Example Tasks

Copy-paste tasks. Mini asks before writing files or running commands,
unless you start it with `--yes`. Use `--read-only` when you only want
answers, with no changes to your computer.

## Students

```bat
py agent.py "Make a 7-day study plan for my psychology exam and save it to study-plan.md"
py agent.py "Read my notes in notes.md and make 20 revision questions in quiz.md"
py agent.py --read-only "Explain the difference between short-term and long-term memory in simple words"
```

## Independent creators

```bat
py agent.py "Research 5 vintage basketball design ideas and save them to ideas.md"
py agent.py "Draft 5 short product titles for a retro NYC basketball tee in titles.md"
py agent.py "Remember: my brand colours are cream, navy, and burnt orange"
```

Next session, Mini recalls that fact from `agent_workspace/memory.md`.

## Safe look-around

```bat
py agent.py --read-only "Fetch https://example.com and summarise it. Do not save anything."
py agent.py --read-only "List my workspace files and tell me what each one is"
```

In read-only mode Mini cannot write files, save memory, or run
commands — even if the model tries, the tool refuses.

## Check your setup (no API key needed)

```bat
py agent.py --self-test
py agent.py --version
```

The self-test runs 12 offline checks: sandbox escape blocking,
file write/read/append, memory, fetch safety, and read-only mode.
