class FoundryClient:
 def __init__(self,http,tokens,endpoint,model):self.h=http;self.tokens=tokens;self.endpoint=endpoint.rstrip("/");self.model=model
 async def model_response(self,a):
  tok=await self.tokens.token();headers={"Authorization":f"Bearer {tok}","Content-Type":"application/json"}
  body={"model":a.get("model",self.model),"input":a["input"]}
  return await self.h.request("POST",f"{self.endpoint}/openai/responses?api-version=2025-04-01-preview",headers=headers,json=body)
 async def search(self,a):
  return {"query":a["query"],"results":[],"note":"register Azure AI Search or Foundry Toolbox search provider in deployment"}
