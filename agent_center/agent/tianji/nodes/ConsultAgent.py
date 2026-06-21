import asyncio
from datetime import datetime

from agent.mcp import mcp_service
from agent.prompts import system_prompt_config
from agent.tianji.nodes.BaseNodeAgent import BaseNodeAgent
from agent.tianji.tools import query_course_by_id


class ConsultAgent(BaseNodeAgent):
    """
    课程咨询智能体
    """


    def system_prompt(self):
        return system_prompt_config.chat_consult_message

    def system_prompt_params(self):
        return {"now": datetime.now()}


    def tools(self):
        def tools(self):
            # return [query_course_by_id]
            # 通过名字获取工具，添加到智能体中使用
            tool = asyncio.run(mcp_service.get_tool("query_course_by_id"))
            return [tool]