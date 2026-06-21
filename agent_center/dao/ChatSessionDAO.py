
import random
import uuid
from collections import defaultdict
from datetime import datetime, date

from django.conf.locale import cs
from sqlalchemy import select, delete, update
from sqlalchemy.orm import scoped_session

from config import logger, get_id, config_manager
from dao.BaseDAO import BaseDAO
from dao.pojo import ChatSession
from vo import SessionVO, Example

class ChatSessionVO:
    """会话展示用的 Value Object"""

    def __init__(self, session_id: str, title: str, update_time: datetime):
        self.session_id = session_id
        self.title = title
        self.update_time = update_time

# 时间分组常量
TODAY = "当天"
LAST_30_DAYS = "最近30天"
LAST_YEAR = "最近1年"
MORE_THAN_YEAR = "1年以上"

# 标准返回消息
SUCCESS_MESSAGE = {"status": "ok"}
NO_CHANGE_MESSAGE = {"status": "ok", "message": "No change"}
class ChatSessionDAO(BaseDAO):
    def create_session(self, num: int, agent_id: int, user_id: int) -> SessionVO:
        """
        创建新的聊天会话，并随机选取示例。

        Args:
            num (int): 随机选取的示例数量
            agent_id (int): 智能体 ID
            user_id (int): 用户 ID

        Returns:
            SessionVO: 会话数据对象，包括示例列表
        """
        logger.debug("开始创建新的 ChatSession（示例数量: %d）", num)
        def _create(session:scoped_session)->SessionVO:
            chat_session = ChatSession(
                id=get_id(),
                session_id=uuid.uuid4().hex,
                agent_id=agent_id,
                user_id=user_id
            )
            session.add(chat_session)
            logger.debug("ChatSession 已创建：id=%s, session_id=%s", chat_session.id, chat_session.session_id)

            session_vo=SessionVO(
                sessionId=chat_session.session_id,
                title=config_manager.get(f"ai.{agent_id}.session.title"),
                describe=config_manager.get(f"ai.{agent_id}.session.describe"),
                examples=self.hot_examples(num, agent_id)
            )


            logger.debug("ChatSession 创建成功，session_id=%s", chat_session.session_id)
            return session_vo


        return self._execute(_create)

    def hot_examples(self, num: int = 3, agent_id: int = 1001):
        examples = config_manager.get(f"ai.{agent_id}.session.examples", [])
        selected_examples = random.sample(examples, min(num, len(examples)))
        return [
            Example(title=e.get("title"), describe=e.get("describe"))
            for e in selected_examples
        ]

    def update_title(self, session_id: str, agent_id: int, title: str):
        """
        更新会话的标题。

        Args:
            session_id (str): 会话 ID
            agent_id (int): 智能体 ID
            title (str): 新标题

        Returns:
            dict: SUCCESS_MESSAGE 或 NO_CHANGE_MESSAGE
        """

        def _update(session: scoped_session):
            stmt = (select(ChatSession)
                    .where(ChatSession.session_id == session_id)  # type: ignore
                    .where(ChatSession.agent_id == agent_id))

            chat_session: ChatSession = session.execute(stmt).scalars().first()
            if not chat_session:
                return None

            if not chat_session.title and title:
                chat_session.title = title[:100]  # 限制长度
            chat_session.update_time = datetime.now()
            return SUCCESS_MESSAGE

        return self._execute(_update)

    def query_history_session(self,agent_id:int,user_id:int):
        def _query_app_info(session:scoped_session):
            stmt=(select(ChatSession)
                  .where(ChatSession.agent_id == agent_id)  # type: ignore
                  .where(ChatSession.user_id == user_id)
                  .where(ChatSession.title.isnot(None))
                  .order_by(ChatSession.update_time.desc())
                  .limit(30)
            )
            chat_sessions=session.execute(stmt).scalars().all()
            if not chat_sessions:
                return {}
            chat_session_vo_list=[
                ChatSessionVO(
                    session_id=cs.session_id,
                    title=cs.title,
                    update_time=cs.update_time
                )
                for cs in chat_sessions
            ]

            now =date.today()
            groups=defaultdict(list)
            for vo in chat_session_vo_list:
                days=abs((now-vo.update_time.date()).days)
                days = abs((now - vo.update_time.date()).days)
                if days == 0:
                    key = TODAY
                elif days <= 30:
                    key = LAST_30_DAYS
                elif days <= 365:
                    key = LAST_YEAR
                else:
                    key = MORE_THAN_YEAR
                groups[key].append(vo)

            order = [MORE_THAN_YEAR, LAST_YEAR, LAST_30_DAYS, TODAY]
            return {key:groups[key] for key in order if key in groups}
        return self._execute(_query_app_info)


    def delete_history_session(self, agent_id: int, user_id: int, session_id: str):
        """
        删除历史会话。

        Args:
            agent_id (int): 智能体 ID
            user_id (int): 用户 ID
            session_id (str): 会话 ID

        Returns:
            dict: SUCCESS_MESSAGE 或 NO_CHANGE_MESSAGE
        """
        def _delete(session:scoped_session):
            stmt=(delete(ChatSession)
                  .where(ChatSession.agent_id == agent_id)  # type: ignore
                  .where(ChatSession.user_id == user_id)
                  .where(ChatSession.session_id == session_id)
            )
            res=session.execute(stmt)
            return SUCCESS_MESSAGE if res.rowcount>0 else NO_CHANGE_MESSAGE
        return self._execute(_delete)




    def update_history_session(self, agent_id: int, user_id: int, session_id: str, title: str):
        """
        更新历史会话标题。

        Args:
            agent_id (int): 智能体 ID
            user_id (int): 用户 ID
            session_id (str): 会话 ID
            title (str): 新标题

        Returns:
            dict: SUCCESS_MESSAGE 或 NO_CHANGE_MESSAGE
        """

        def _update(session: scoped_session):
            stmt = (update(ChatSession)
                    .where(ChatSession.agent_id == agent_id)  # type: ignore
                    .where(ChatSession.user_id == user_id)
                    .where(ChatSession.session_id == session_id)
                    .values(title=title[:100]))  # 限制标题长度
            res = session.execute(stmt)
            return SUCCESS_MESSAGE if res.rowcount > 0 else NO_CHANGE_MESSAGE

        return self._execute(_update)















chat_session_dao=ChatSessionDAO()