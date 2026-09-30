from foundry_platform.core.models import Plan,Step
class Supervisor:
 def plan(self,s):
  m=s["message"].lower();steps=[]
  if any(x in m for x in ["research","find","latest","web"]):steps.append(Step(objective="research authoritative sources",agent="research"))
  steps.append(Step(objective="retrieve enterprise knowledge",agent="knowledge"))
  if any(x in m for x in ["analyze","data","report","compare"]):steps.append(Step(objective="analyze grounded evidence",agent="analyst"))
  if any(x in m for x in ["code","implement","debug"]):steps.append(Step(objective="produce governed engineering artifact",agent="coder"))
  if any(x in m for x in ["tool","mcp","action"]):steps.append(Step(objective="inspect governed toolbox",agent="mcp"))
  steps += [Step(objective="security review",agent="security"),Step(objective="critic review",agent="critic"),Step(objective="synthesize verified result",agent="synthesizer")]
  for i in range(1,len(steps)):steps[i].depends_on=[steps[i-1].id]
  return Plan(goal=s["message"],steps=steps).model_dump()
 def next(self,p):
  for x in p["steps"]:
   if x["status"]=="pending" and all(next(y for y in p["steps"] if y["id"]==d)["status"]=="done" for d in x["depends_on"]):return x
 def review(self,s):
  p=s["plan"];a=s["active_step"]
  for x in p["steps"]:
   if x["id"]==a["id"]:x["attempts"]+=1;x["status"]="done" if s.get("last_result",{}).get("ok") else "failed";x["result"]=s.get("last_result")
  return p
