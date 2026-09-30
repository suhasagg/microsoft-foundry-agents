class Agent:
 def __init__(self,gateway=None,memory=None,knowledge=None):self.g=gateway;self.memory=memory;self.knowledge=knowledge
 async def run(self,state):raise NotImplementedError
