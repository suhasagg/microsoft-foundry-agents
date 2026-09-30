from azure.identity.aio import DefaultAzureCredential
class TokenBroker:
 def __init__(self):self.credential=DefaultAzureCredential()
 async def token(self,scope="https://ai.azure.com/.default"):
  return (await self.credential.get_token(scope)).token
 async def close(self):await self.credential.close()
