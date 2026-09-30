from .base import Agent
class CoderAgent(Agent):
 async def run(self,s):
  artifact={"type":"code_plan","objective":s["active_step"]["objective"],"note":"execution delegated only through governed tools"};return {"artifacts":s.get("artifacts",[])+[artifact],"last_result":{"ok":True,"artifact":artifact}}
