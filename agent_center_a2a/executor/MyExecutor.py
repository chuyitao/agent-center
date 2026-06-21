from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.types import TaskArtifactUpdateEvent, TaskStatusUpdateEvent, TaskStatus, TaskState
from a2a.utils import new_text_artifact

from agent.BaseAgent import BaseAgent
from agent.result.CourseInfo import CourseInfo
from agent.result.PrePlaceOrder import PrePlaceOrder
from util import JsonUtil


class MyExecutor(AgentExecutor):
    def __init__(self, agent: BaseAgent):
        """
        初始化执行器。

        参数:
            agent (BaseAgent): 业务层的智能体对象，必须实现 execute(message) 方法，
                               且返回一个异步生成器，按流式输出内容。
        """
        self.agent = agent

    async def execute(self, context: RequestContext, event_queue: EventQueue) -> None:
        if not context.message:
            raise Exception('No message provided')
        res=self.agent.execute(context.message)
        tool_result={}
        async for event in res:
            if event.get("done",False):
                break
            elif not event.get("tool",False):
                message = TaskArtifactUpdateEvent(
                    context_id=context.context_id,
                    task_id=context.task_id,
                    artifact=new_text_artifact(
                        name="current_result",  # 客户端可根据 name 识别当前内容
                        text=event.get("content",""),  # LLM 产生的文本
                    ),
                )
                await event_queue.enqueue_event(message)
            else:
                _content=event.get("content","")
                if _content:
                    if event.get("name") == "query_course_by_id":
                        course_info = JsonUtil.to_obj(_content, CourseInfo)
                        tool_result[f"courseInfo_{course_info.id}"] = course_info
                    elif event.get("name") == "pre_place_order":
                        order = JsonUtil.to_obj(_content, PrePlaceOrder)
                        tool_result["prePlaceOrder"] = order

        # 定义元数据，将请求id和工具调用结果一起返回给客户端
        request_id = context.message.metadata.get("request_id", "")
        metadata = {"request_id": request_id}
        if tool_result:
            # 如果存在工具调用结果，则写入 metadata，随最终事件输出
            metadata["tool_result"] = tool_result

            # -----------------------------------------------
            # 推送任务最终状态（completed）
            # -----------------------------------------------

        status = TaskStatusUpdateEvent(
            context_id=context.context_id,
            task_id=context.task_id,
            status=TaskStatus(state=TaskState.completed),  # 标记任务已完成
            final=True,  # 表示最后一个事件
            metadata=metadata  # 附带元数据返回
        )
        await event_queue.enqueue_event(status)

    async def cancel(self, context: RequestContext, event_queue: EventQueue) -> None:
        """
        取消任务（当前不支持）。

        A2A 框架可能调用此接口取消任务，当前场景不支持，因此直接抛出异常。
        """
        raise Exception("cancel not supported")