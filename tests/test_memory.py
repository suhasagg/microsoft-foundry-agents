import pytest
from foundry_platform.memory.store import MemoryStore
from foundry_platform.core.models import MemoryRecord
@pytest.mark.asyncio
async def test_tenant_isolation():
 s=MemoryStore();await s.put(MemoryRecord(layer="episodic",tenant_id="a",key="incident",text="retry provider"))
 assert await s.search("a","incident",layers=["episodic"])
 assert not await s.search("b","incident",layers=["episodic"])
@pytest.mark.asyncio
async def test_user_scope():
 s=MemoryStore();await s.put(MemoryRecord(layer="preference",tenant_id="a",user_id="u1",key="format",text="concise report"))
 assert await s.search("a","report",layers=["preference"],user_id="u1")
 assert not await s.search("a","report",layers=["preference"],user_id="u2")
