from a2a.server.agent_execution import AgentExecutor

from agent import buy_agent
from agent.BuyAgent import BuyAgent
from app.BaseApp import BaseApp
from executor.MyExecutor import MyExecutor


class BuyApp(BaseApp):
    def app_type(self):
        return "buy"

    def agent_executor(self) -> AgentExecutor:
        return MyExecutor(buy_agent)


buy_app=BuyApp()