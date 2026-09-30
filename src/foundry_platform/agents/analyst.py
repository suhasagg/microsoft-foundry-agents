from .base import Agent
class AnalystAgent(Agent):
 async def run(self,s):
  ev=s.get("evidence",[]);summary={"evidence_count":len(ev),"sources":[x.get("source","knowledge") for x in ev]};return {"artifacts":s.get("artifacts",[])+[{"type":"analysis","data":summary}],"last_result":{"ok":True,"analysis":summary}}
