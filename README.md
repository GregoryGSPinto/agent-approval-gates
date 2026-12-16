# agent-approval-gates

A small example of how an AI agent can have different levels of autonomy.

| Level | Rule |
|-------|------|
| L1 | The agent runs the tool alone. |
| L2 | One person must approve first. |
| L3 | Two different people must approve first. |

Every step (request, approval, rejection, run, failure) goes into an audit log.
Each entry is chained to the previous one with a hash, so changing an old entry is detected.

The tools are fake. They only change an in-memory dictionary.

## Run

Python 3.9+ and no other packages.

```
python3 -m unittest discover -s tests -v
python3 demo.py
```

## Files

- `agent_gates/gates.py`: the agent, levels and approval rules
- `agent_gates/audit.py`: hash-chained audit log
- `agent_gates/fake_tools.py`: fake tools for each level
- `tests/test_gates.py`: tests

## Notice

This is an example for learning. It is not production code. It has no login, no storage and no real tools.
