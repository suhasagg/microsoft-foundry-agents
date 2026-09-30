from foundry_platform.tools.gateway import Gateway
from foundry_platform.memory.store import MemoryStore
from foundry_platform.memory.manager import MemoryManager
from foundry_platform.rag.knowledge import Knowledge
from foundry_platform.providers.http import HTTP
from foundry_platform.providers.azure_identity import TokenBroker
from foundry_platform.providers.foundry import FoundryClient
from foundry_platform.mcp.toolbox import ToolboxClient
def build_runtime(cfg):
 from foundry_platform.agents.research import ResearchAgent
 from foundry_platform.agents.knowledge import KnowledgeAgent
 from foundry_platform.agents.analyst import AnalystAgent
 from foundry_platform.agents.coder import CoderAgent
 from foundry_platform.agents.workflow import WorkflowAgent
 from foundry_platform.agents.tool import ToolAgent
 from foundry_platform.agents.mcp import MCPAgent
 from foundry_platform.agents.security import SecurityAgent
 from foundry_platform.agents.memory import MemoryAgent
 from foundry_platform.agents.critic import CriticAgent
 from foundry_platform.agents.verifier import VerifierAgent
 from foundry_platform.agents.synthesizer import SynthesizerAgent
 g=Gateway();mem=MemoryManager(MemoryStore());kb=Knowledge([]);tokens=TokenBroker();fc=FoundryClient(HTTP(),tokens,cfg.foundry_project_endpoint,cfg.foundry_model_name);tb=ToolboxClient(cfg.foundry_toolbox_mcp_endpoint,tokens)
 g.register("foundry.model",fc.model_response);g.register("foundry.search",fc.search);g.register("toolbox.list",tb.list_tools)
 kw={"gateway":g,"memory":mem,"knowledge":kb}
 return {n:c(**kw) for n,c in {"research":ResearchAgent,"knowledge":KnowledgeAgent,"analyst":AnalystAgent,"coder":CoderAgent,"workflow":WorkflowAgent,"tool":ToolAgent,"mcp":MCPAgent,"security":SecurityAgent,"memory":MemoryAgent,"critic":CriticAgent,"verifier":VerifierAgent,"synthesizer":SynthesizerAgent}.items()}
