from langgraph.types import interrupt
from foundry_platform.security.policy import Policy
from foundry_platform.security.audit import Audit
class Gateway:
 def __init__(self,roles=None):self.handlers={};self.roles=set(roles or []);self.policy=Policy();self.audit=Audit();self.completed={}
 def register(self,name,handler):self.handlers[name]=handler
 async def call(self,a):
  d=self.policy.decide(a,self.roles);self.audit.append({"action":a.model_dump(mode="json"),"decision":d.__dict__})
  if not d.allow:return {"ok":False,"error":d.reason}
  if d.approval:
   x=interrupt({"type":"approval","action":a.model_dump(mode="json"),"reason":d.reason})
   if not (x is True or isinstance(x,dict) and x.get("approve")):return {"ok":False,"error":"approval denied"}
  if a.idempotency_key and a.idempotency_key in self.completed:return self.completed[a.idempotency_key]
  h=self.handlers.get(a.tool)
  if not h:return {"ok":False,"error":"tool unavailable"}
  try:r={"ok":True,"output":await h(a.args)}
  except Exception as e:r={"ok":False,"error":type(e).__name__+":"+str(e)[:500]}
  if a.idempotency_key and r["ok"]:self.completed[a.idempotency_key]=r
  return r
