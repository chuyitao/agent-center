import asyncio
import uuid
from typing import AsyncIterable, Optional

from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from langgraph.constants import START, END
from langgraph.graph.state import CompiledStateGraph, StateGraph
from langgraph.types import StateSnapshot

from agent.BaseAgent import BaseAgent, make_sse_event, format_sse_data, STOP_EVENT
from agent.tianji.RouteState import RouteState
from agent.tianji.nodes import BuyAgent, IntentAgent, RecommendAgent, ConsultAgent, KnowledgeAgent, UnknownAgent
from agent.tianji.tools import CourseInfo
from agent.tianji.tools.result import PrePlaceOrder
from common import INTENT_TO_AGENT
from config import logger, get_async_pg_pool
from dao import chat_session_dao
from util import JsonUtil


class RouterAgent(BaseAgent):
    def __init__(self):
        self.graph:Optional[CompiledStateGraph]=None
        self.checkpointer:Optional[AsyncPostgresSaver]=None


    async def execute(self, question: str, session_id: str, user_token: str) -> AsyncIterable[str]:
        try:
            request_id=uuid.uuid4().hex
            self.reset_stop(session_id)
            chat_session_dao.update_title(session_id, self.id(), question)

            inputs={
                "messages":HumanMessage(question)
            }
            config=RunnableConfig(
                configurable={
                    "thread_id":session_id,
                    "user_token":user_token,
                    "request_id":request_id,
                }
            )
            res = self.graph.astream(input=inputs, config=config, stream_mode="messages", subgraphs=True)

            # 工具调用的执行结果
            tool_result = {}
            try:
                async for node_info,(message,metadata) in res:
                    if self.is_stop(session_id):
                        await res.aclose()
                        break
                    tags=metadata.get("tags",[])
                    if "IntentAgent" in tags:
                        continue
                    if isinstance(message,ToolMessage):
                        if not message.status=="success":
                            continue
                        _content=message.content
                        if _content:
                            if message.name=="query_course_by_id":
                                course_info=JsonUtil.to_obj(_content,CourseInfo)
                                tool_result[f"courseInfo_{course_info.id}"] = course_info
                            elif message.name == "pre_place_order":
                                order = JsonUtil.to_obj(_content, PrePlaceOrder)
                                tool_result["prePlaceOrder"] = order

                        continue
                    content=getattr(message,"content",None)
                    if not content:
                        continue
                    yield make_sse_event(1001,content)
            except asyncio.CancelledError:
                    # 客户端中断，也需要安全关闭流
                await res.aclose()
                raise
            if tool_result:
                yield make_sse_event(1003,tool_result)
        except Exception as e:
            logger.exception("RouterAgent error")
            yield make_sse_event(2001,str(e))


        yield format_sse_data(STOP_EVENT)

    def id(self) -> int:
        return 1001

    async def session_detail(self, user_id: int, session_id: str) -> list:
        """
        查询指定 session 的消息历史（从 LangGraph 的 Checkpointer 中恢复）。

        同时会自动解析 ToolMessage，用于还原“查询课程/预下单”的参数结构。
        """
        config = RunnableConfig(configurable={"thread_id": session_id})
        state_snapshot: StateSnapshot = await self.graph.aget_state(config)
        messages = state_snapshot.values.get("messages", [])

        result = []
        tool_message: Optional[ToolMessage] = None
        for message in messages:
            msg_type = ""
            content = message.content
            params = {}

            # 用户消息
            if isinstance(message, HumanMessage):
                msg_type = "USER"

            # 模型回复消息
            elif isinstance(message, AIMessage):
                msg_type = "ASSISTANT"
                # 如果 AIMessage 紧随 ToolMessage，恢复工具返回内容
                if tool_message:
                    _content = tool_message.content
                    if tool_message.name == "query_course_by_id":
                        course_info = JsonUtil.to_obj(_content, CourseInfo)
                        params = {f"courseInfo_{course_info.id}": course_info}
                    elif tool_message.name == "pre_place_order":
                        order = JsonUtil.to_obj(_content, PrePlaceOrder)
                        params = {"prePlaceOrder":order}
                    tool_message = None
            elif isinstance(message, ToolMessage):
                tool_message=message

            # 将有效消息加入结果结构
            if msg_type and content:
                result.append({"type": msg_type, "content": content, "params": params})

        return result

    async def delete_session(self, session_id: str):
        await self.checkpointer.adelete_thread(session_id)

    async def init(self):
        await self.check_table()
        async_pg_pool=await get_async_pg_pool()
        self.checkpointer=AsyncPostgresSaver(conn=async_pg_pool)
        self.init_graph()



    # 声明用于 Graph 的所有节点智能体（节点 = 子 Agent）
    AGENTS = {
        "intent_agent": IntentAgent(),
        "recommend_agent": RecommendAgent(),
        "buy_agent": BuyAgent(),
        "consult_agent": ConsultAgent(),
        "knowledge_agent": KnowledgeAgent(),
        "unknown_agent": UnknownAgent(),
    }
    def init_graph(self):
        builder = StateGraph(RouteState)

        for name,agent in self.AGENTS.items():
            builder.add_node(name,agent.execute)

        builder.add_edge(START,"intent_agent")
        def intent_router_gate(state: RouteState):
            intent = state.get("intent", "UNKNOWN")
            logger.debug(f"【IntentAgent】智能体识别到的意图：{intent}")
            return intent
        builder.add_conditional_edges("intent_agent",intent_router_gate,INTENT_TO_AGENT)
        for target in INTENT_TO_AGENT.values():
            builder.add_edge(target, END)
        self.graph=builder.compile(checkpointer=self.checkpointer)


    async def check_table(self):
        """
        检查数据库中是否存在会话记忆相关的表，如果不存在则创建
        """
        async_pg_pool = await get_async_pg_pool()
        conn = None
        try:
            # 先创建一个临时checkpointer，用于检查数据库中相关的表是否存在，如果不存在则创建
            conn = await async_pg_pool.getconn()
            await conn.set_autocommit(True)  # 设置自动提交，不使用显式事务块
            checkpointer = AsyncPostgresSaver(conn=conn)
            await checkpointer.setup()  # 如果会话记忆相关的表不存在，会自动创建
        finally:
            if conn is not None:
                await async_pg_pool.putconn(conn)


router_agent=RouterAgent()






