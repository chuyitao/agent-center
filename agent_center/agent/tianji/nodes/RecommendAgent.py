from agent.mcp import mcp_service
from agent.tianji.nodes.BaseNodeAgent import BaseNodeAgent
from agent.prompts import system_prompt_config

import asyncio

class RecommendAgent(BaseNodeAgent):
    """
    课程推荐智能体
    """

    def system_prompt(self):
        return system_prompt_config.chat_recommend_message

    def tools(self) -> list:
        course_tool = asyncio.run(mcp_service.get_tool("query_course_by_id"))
        recommend_tool = asyncio.run(mcp_service.get_tool("query_recommend_data"))
        return [course_tool, recommend_tool]