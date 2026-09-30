from foundry_platform.core.models import MemoryRecord
class MemoryStore:
 def __init__(self):self.rows=[]
 async def put(self,r:MemoryRecord):self.rows.append(r);return r.model_dump()
 async def search(self,tenant_id,q,layers=None,user_id=None,thread_id=None,k=10):
  terms=set(q.lower().split());out=[]
  for r in self.rows:
   if r.tenant_id!=tenant_id or layers and r.layer not in layers:continue
   if r.user_id not in (None,user_id) or r.thread_id not in (None,thread_id):continue
   score=len(terms&set((r.key+" "+r.text).lower().split()))*r.confidence
   if score:out.append((score,r))
  return [r.model_dump() for _,r in sorted(out,key=lambda x:x[0],reverse=True)[:k]]
