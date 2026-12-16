from agent_gates import Agent, ApprovalRequired
from agent_gates import fake_tools as ft

agent = Agent(ft.default_tools())
print(agent.request("read_report", name="weekly"))
try:
    agent.request("refund_customer", customer="demo-customer", amount=25)
except ApprovalRequired as r:
    pid = r.args[0]
    agent.approve(pid, "ana")
    agent.approve(pid, "bia")
for e in agent.audit.entries:
    print(e["n"], e["event"], e["data"])
print("audit chain ok:", agent.audit.verify())
