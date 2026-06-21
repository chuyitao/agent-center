from agent.BaseAgent import BaseAgent
from agent.tianji import router_agent,text_agent
from agent.tja2a import tja2a_agent

AGENTS: dict[int,BaseAgent]={
    router_agent.id():router_agent,
    text_agent.id():text_agent,
    tja2a_agent.id():tja2a_agent
}

if __name__ == '__main__':
    print(AGENTS.get(1001))








