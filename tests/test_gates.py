import unittest

from agent_gates import Agent, ApprovalRequired, Denied
from agent_gates import fake_tools as ft


class GateTests(unittest.TestCase):
    def setUp(self):
        for v in ft.STATE.values():
            v.clear()
        self.agent = Agent(ft.default_tools())

    def test_l1_runs_alone(self):
        self.assertEqual(self.agent.request("read_report", name="q1"), "fake report: q1")

    def test_l2_waits_for_one_approval(self):
        with self.assertRaises(ApprovalRequired) as cm:
            self.agent.request("send_email", to="a@example.com", subject="hi")
        self.assertEqual(ft.STATE["emails_sent"], [])
        p = self.agent.approve(cm.exception.args[0], "ana")
        self.assertTrue(p.done)
        self.assertEqual(len(ft.STATE["emails_sent"]), 1)

    def test_l3_needs_two_different_people(self):
        with self.assertRaises(ApprovalRequired) as cm:
            self.agent.request("refund_customer", customer="c1", amount=10)
        pid = cm.exception.args[0]
        self.agent.approve(pid, "ana")
        self.assertEqual(ft.STATE["refunds"], [])
        with self.assertRaises(Denied):
            self.agent.approve(pid, "ana")
        self.assertEqual(ft.STATE["refunds"], [])
        self.agent.approve(pid, "bia")
        self.assertEqual(ft.STATE["refunds"], [("c1", 10)])

    def test_rejected_never_runs(self):
        with self.assertRaises(ApprovalRequired) as cm:
            self.agent.request("delete_records", table="t")
        self.agent.reject(cm.exception.args[0], "ana")
        with self.assertRaises(Denied):
            self.agent.approve(cm.exception.args[0], "bia")
        self.assertEqual(ft.STATE["records_deleted"], [])

    def test_unknown_tool_denied(self):
        with self.assertRaises(Denied):
            self.agent.request("format_disk")

    def test_audit_log_records_and_detects_tampering(self):
        self.agent.request("read_report", name="x")
        with self.assertRaises(ApprovalRequired) as cm:
            self.agent.request("send_email", to="a@example.com", subject="s")
        self.agent.approve(cm.exception.args[0], "ana")
        events = [e["event"] for e in self.agent.audit.entries]
        self.assertEqual(events, ["tool_ran", "approval_requested", "approved", "tool_ran"])
        self.assertTrue(self.agent.audit.verify())
        self.agent.audit.entries[1]["data"]["tool"] = "other"
        self.assertFalse(self.agent.audit.verify())


if __name__ == "__main__":
    unittest.main()
