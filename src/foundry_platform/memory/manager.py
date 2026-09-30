from foundry_platform.core.models import MemoryRecord
LAYERS=["working","episodic","semantic","procedural","preference","artifact","organization"]
class MemoryManager:
 def __init__(self,s):self.s=s
 async def hydrate(self,st):
  kw=dict(tenant_id=st["tenant_id"],q=st["message"],user_id=st.get("user_id"),thread_id=st["thread_id"])
  return {x:await self.s.search(**kw,layers=[x],k=8) for x in LAYERS}
 async def remember(self,st,layer,key,text,thread=False,**kw):
  r=MemoryRecord(layer=layer,tenant_id=st["tenant_id"],user_id=kw.get("user_id",st.get("user_id")),thread_id=st["thread_id"] if thread else None,key=key,text=text,confidence=kw.get("confidence",1),provenance=kw.get("provenance",{}),tags=kw.get("tags",[]));return await self.s.put(r)
