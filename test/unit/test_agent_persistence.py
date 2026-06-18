from typing import Any
from uuid import uuid4

from app.core.agent.agent import AgentConfig, Profile
from app.core.agent.expert import Expert
from app.core.agent.leader import Leader
from app.core.dal.dao.agent_dao import AgentDao
from app.core.dal.database import DbSession
from app.core.dal.init_db import init_db
from app.core.memory.memory import Memory
from app.core.model.task import Task
from app.core.reasoner.reasoner import Reasoner
from app.core.service.agent_service import AgentService
from app.core.workflow.workflow import BuiltinWorkflow

# only initialize the DB and the AgentDao here (not the full ServiceFactory/init_server, which
# also brings up KnowledgeBaseService and its dbgpt dependency that this test does not need)
init_db()
if not AgentDao.instance:
    AgentDao(session=DbSession())
if not AgentService.instance:
    AgentService()


class StubReasoner(Reasoner):
    """Minimal reasoner stub, sufficient to build an AgentConfig without calling an LLM."""

    async def infer(self, task: Task) -> str:
        raise NotImplementedError

    async def update_knowledge(self, data: Any) -> None:
        raise NotImplementedError

    async def evaluate(self, data: Any) -> Any:
        raise NotImplementedError

    async def conclude(self, reasoner_memory: Memory) -> str:
        raise NotImplementedError

    def init_memory(self, task: Task) -> Memory:
        raise NotImplementedError

    def get_memory(self, task: Task) -> Memory:
        raise NotImplementedError


def _agent_config(name: str) -> AgentConfig:
    return AgentConfig(
        profile=Profile(name=name, description="test agent"),
        reasoner=StubReasoner(),
        workflow=BuiltinWorkflow(),
    )


def test_agent_service_persists_leader_on_set():
    """AgentService.set_leadder() should persist the leader's configuration via AgentDao."""
    leader = Leader(agent_config=_agent_config(f"leader_{uuid4()}"))

    agent_service: AgentService = AgentService.instance
    agent_service.set_leadder(leader)

    agent_dao: AgentDao = AgentDao.instance
    saved = agent_dao.get_by_id(leader.get_id())

    assert saved is not None
    assert saved.name == leader.get_profile().name
    assert saved.agent_type == "leader"


def test_agent_service_persists_expert_on_add():
    """AgentService.add_expert() should persist the expert's configuration via AgentDao."""
    leader = Leader(agent_config=_agent_config(f"leader_{uuid4()}"))
    agent_service: AgentService = AgentService.instance
    agent_service.set_leadder(leader)

    expert = Expert(agent_config=_agent_config(f"expert_{uuid4()}"))
    agent_service.add_expert(expert)

    agent_dao: AgentDao = AgentDao.instance
    saved = agent_dao.get_by_id(expert.get_id())

    assert saved is not None
    assert saved.name == expert.get_profile().name
    assert saved.agent_type == "expert"
    assert expert in leader.state.list_experts()


def test_agent_dao_round_trips_agent_config():
    """AgentDao should be able to rebuild an AgentConfig equivalent to the one persisted."""
    leader = Leader(agent_config=_agent_config(f"leader_{uuid4()}"))

    agent_dao: AgentDao = AgentDao.instance
    agent_dao.save_agent_config(leader)

    rebuilt_config = agent_dao.get_agent_config(leader.get_id())

    assert rebuilt_config is not None
    assert rebuilt_config.profile.name == leader.get_profile().name


def test_agent_dao_get_leader_returns_active_leader():
    leader = Leader(agent_config=_agent_config(f"leader_{uuid4()}"))

    agent_dao: AgentDao = AgentDao.instance
    agent_dao.save_agent_config(leader)

    leader_do = agent_dao.get_leader()

    assert leader_do is not None
    assert leader_do.agent_type == "leader"
    assert leader_do.is_active is True
