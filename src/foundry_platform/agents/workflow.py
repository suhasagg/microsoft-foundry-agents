from .base import Agent
class WorkflowAgent(Agent):
 async def run(self,s):
  return {"last_result":{"ok":True,"workflow":{"thread_id":s["thread_id"],"objective":s["active_step"]["objective"],"status":"evaluated"}}}
