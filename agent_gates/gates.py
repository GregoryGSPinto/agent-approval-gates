"""Autonomy levels for an AI agent.

L1: runs alone.
L2: needs one approval.
L3: needs two approvals from two different people.
"""
from dataclasses import dataclass, field
from enum import IntEnum
from typing import Callable

from .audit import AuditLog


class Level(IntEnum):
    L1 = 1
    L2 = 2
    L3 = 3


class ApprovalRequired(Exception):
    pass


class Denied(Exception):
    pass


@dataclass
class Tool:
    name: str
    level: Level
    fn: Callable[..., object]


@dataclass
class Pending:
    id: int
    tool: str
    args: dict
    needed: int
    approvals: list = field(default_factory=list)
    done: bool = False
    result: object = None


class Agent:
    def __init__(self, tools, audit=None):
        self.tools = {t.name: t for t in tools}
        self.audit = audit or AuditLog()
        self.pending = {}
        self._next = 1

    def request(self, tool_name, **args):
        """Ask the agent to run a tool. L1 runs now; L2/L3 wait for approvals."""
        tool = self.tools.get(tool_name)
        if tool is None:
            self.audit.record("unknown_tool", tool=tool_name)
            raise Denied(f"unknown tool: {tool_name}")
        if tool.level == Level.L1:
            return self._run(tool, args, approvers=[])
        p = Pending(self._next, tool_name, args, needed=int(tool.level) - 1)
        self._next += 1
        self.pending[p.id] = p
        self.audit.record("approval_requested", id=p.id, tool=tool_name, level=tool.level.name, args=args)
        raise ApprovalRequired(p.id)

    def approve(self, pending_id, person):
        p = self.pending.get(pending_id)
        if p is None or p.done:
            raise Denied("no such open request")
        if person in p.approvals:
            self.audit.record("duplicate_approval_refused", id=p.id, person=person)
            raise Denied("the same person cannot approve twice")
        p.approvals.append(person)
        self.audit.record("approved", id=p.id, person=person, count=len(p.approvals), needed=p.needed)
        if len(p.approvals) >= p.needed:
            p.done = True
            p.result = self._run(self.tools[p.tool], p.args, approvers=list(p.approvals))
        return p

    def reject(self, pending_id, person):
        p = self.pending.get(pending_id)
        if p is None or p.done:
            raise Denied("no such open request")
        p.done = True
        self.audit.record("rejected", id=p.id, person=person)

    def _run(self, tool, args, approvers):
        try:
            result = tool.fn(**args)
        except Exception as exc:
            self.audit.record("tool_failed", tool=tool.name, args=args, error=str(exc))
            raise
        self.audit.record("tool_ran", tool=tool.name, level=tool.level.name, args=args, approvers=approvers)
        return result
