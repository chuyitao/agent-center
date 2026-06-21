from abc import ABC, abstractmethod
from dataclasses import dataclass

from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain_core.messages import SystemMessage
from langchain_core.runnables import RunnableConfig

from agent.tianji.RouteState import RouteState
from config import config_manager


@dataclass
class ToolContext:
    user_token:str
    request_id:str

class BaseNodeAgent(ABC):


    def __init__(self,provider: str = "openai"):
        """
                初始化智能体基础配置与模型。

                :param provider: 模型提供方（默认 openai），将从 config_manager 中读取对应配置。
                """
        cfg = config_manager
        prefix = f"ai.{provider}"

        # 读取模型基础配置
        self.model_name = cfg.get(f"{prefix}.model")
        self.api_key = cfg.get(f"{prefix}.api-key")
        self.base_url = cfg.get(f"{prefix}.base-url")
        self.temperature = float(cfg.get(f"{prefix}.temperature", 0.7))
        self.timeout = int(cfg.get(f"{prefix}.timeout", 60))


        self.llm=init_chat_model(
            model=self.model_name,
            model_provider="openai",  # 使用 openai 协议风格的统一接口
            api_key=self.api_key,
            base_url=self.base_url,
            temperature=self.temperature,
            timeout=self.timeout,
            tags=[self.__class__.__name__]  # 为该模型调用添加 tag，用于后续追踪/过滤
        )


        self.agent=create_agent(
            model=self.llm,
            tools=self.tools()
        )

    def tools(self):
        """
        返回当前智能体支持的工具列表。

        默认返回空列表，子类可重写此方法以提供工具能力。
        """
        return []

    @abstractmethod
    def system_prompt(self)->str:
        pass

    def do_result(self, messages):
        """
        处理 agent 返回的最终消息列表。

        默认行为：
        - 返回 {"messages": messages}
        - 子类可根据业务需要重写此方法，提取内容、结构化结果等。

        :param messages: 来自 LangChain agent 的消息（已过滤 system message）
        """
        return {"messages": messages}

    def system_prompt_params(self):
        """
        返回用于填充系统提示词 format 的参数。

        子类可重写该方法向 system prompt 动态注入上下文数据。
        """
        return {}

    async def execute(self,state:RouteState,config:RunnableConfig):
        messages = state["messages"]
        new_messages=messages.copy()
        params=self.system_prompt_params()
        system_msg=SystemMessage(self.system_prompt().format(**params))
        if len(new_messages)>= 1:
            new_messages.insert(-1,system_msg)
        else:
            new_messages.append(system_msg)

        configurable=config.get("configurable",{})
        user_token = configurable.get("user_token", {})
        request_id = configurable.get("request_id", {})
        res=await self.agent.ainvoke(
            input={"messages":new_messages},
            context=ToolContext(
                user_token=user_token,
                request_id=request_id
            )
        )
        res_messages=[
            m for m in res["messages"]
            if not isinstance(m,SystemMessage)
        ]
        return self.do_result(res_messages)
















