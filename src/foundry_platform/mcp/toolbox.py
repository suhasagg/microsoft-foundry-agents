import httpx
class ToolboxClient:
 def __init__(self,endpoint,token_broker):self.endpoint=endpoint;self.tokens=token_broker
 async def _headers(self):return {"Authorization":f"Bearer {await self.tokens.token()}"}
 async def list_tools(self,args=None):
  if not self.endpoint:return {"tools":[],"configured":False}
  async with httpx.AsyncClient(timeout=20) as c:
   r=await c.post(self.endpoint,headers=await self._headers(),json={"jsonrpc":"2.0","id":"1","method":"tools/list","params":{}});r.raise_for_status();return r.json()
 async def call_tool(self,name,args):
  async with httpx.AsyncClient(timeout=30) as c:
   r=await c.post(self.endpoint,headers=await self._headers(),json={"jsonrpc":"2.0","id":"1","method":"tools/call","params":{"name":name,"arguments":args}});r.raise_for_status();return r.json()
