from langgraph.graph import StateGraph,START,END
from langgraph.checkpoint.memory import InMemorySaver
from foundry_platform.core.models import State
from foundry_platform.agents.supervisor import Supervisor
def build(agents,checkpointer=None):
 sup=Supervisor();g=StateGraph(State)
 async def hydrate(s):
  x=await agents["memory"].run(s);return {**x,"iteration":0,"max_iterations":20,"evidence":s.get("evidence",[]),"artifacts":s.get("artifacts",[])}
 async def plan(s):return {"plan":sup.plan(s)}
 async def dispatch(s):return {"active_step":sup.next(s["plan"]) or {}}
 async def review(s):return {"plan":sup.review(s),"iteration":s.get("iteration",0)+1}
 def route(s):
  if any(x["status"]=="failed" for x in s["plan"]["steps"]) or s.get("iteration",0)>=s.get("max_iterations",20):return "verify"
  return "dispatch" if sup.next(s["plan"]) else "verify"
 async def verify(s):return await agents["verifier"].run(s)
 g.add_node("hydrate",hydrate);g.add_node("plan",plan);g.add_node("dispatch",dispatch);g.add_node("review",review);g.add_node("verify",verify)
 runnable=[n for n in agents if n not in ("memory","verifier")]
 for n in runnable:g.add_node(n,agents[n].run);g.add_edge(n,"review")
 g.add_edge(START,"hydrate");g.add_edge("hydrate","plan");g.add_edge("plan","dispatch")
 g.add_conditional_edges("dispatch",lambda s:s["active_step"]["agent"],{n:n for n in runnable})
 g.add_conditional_edges("review",route,{"dispatch":"dispatch","verify":"verify"});g.add_edge("verify",END)
 return g.compile(checkpointer=checkpointer or InMemorySaver())
