package com.tianji.aigc.service.impl;

import cn.hutool.core.bean.BeanUtil;
import cn.hutool.core.collection.CollStreamUtil;
import com.tianji.aigc.constant.Constant;
import com.tianji.aigc.enums.MessageTypeEnum;
import com.tianji.aigc.service.AuthService;
import com.tianji.aigc.service.ChatSessionService;
import com.tianji.aigc.vo.ChatSessionVO;
import com.tianji.aigc.vo.MessageVO;
import com.tianji.aigc.vo.SessionVO;
import com.tianji.api.client.ac.AgentCenterClient;
import com.tianji.common.utils.UserContext;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

@Slf4j
@Service
@RequiredArgsConstructor
public class ChatSessionServiceImpl implements ChatSessionService {

    /** AgentCenter 平台的 Feign 客户端，用于远程调用 */
    private final AgentCenterClient agentCenterClient;

    /** AuthService 用于获取有效 token（带缓存逻辑） */
    private final AuthService authService;

    /**
     * 创建新的对话 session
     *
     * @param num 对话轮数或会话数量（由业务决定）
     * @return 创建完成的 SessionVO 信息
     */
    @Override
    public SessionVO createSession(Integer num) {

        // 1. 获取访问 AgentCenter 的 token（自动从 Redis 缓存获取）
        var token = this.authService.getToken();

        // 2. 获取当前登录用户 ID
        var userId = UserContext.getUser();

        // 3. 调用 AgentCenter 平台创建 session
        //    参数：会话数量、Agent ID、用户 ID、token
        var sessionDTO = this.agentCenterClient.createSession(
                num,
                Constant.AGENT_ID,
                userId,
                token
        );

        // 4. 将远程返回的 SessionDTO 转为 SessionVO 返回给前端
        return BeanUtil.toBean(sessionDTO, SessionVO.class);
    }

    @Override
    public List<SessionVO.Example> hotExamples(Integer num) {
        var token = this.authService.getToken();
        var hotExamples = this.agentCenterClient.hotExamples(num, Constant.AGENT_ID, token);
        return BeanUtil.copyToList(hotExamples, SessionVO.Example.class);
    }

    @Override
    public Map<String, List<ChatSessionVO>> queryHistorySession() {
        var token = this.authService.getToken();
        var userId = UserContext.getUser();
        var historySession = this.agentCenterClient.queryHistorySession(Constant.AGENT_ID, userId, token);
        var result = new HashMap<String, List<ChatSessionVO>>();
        for (var entry : historySession.entrySet()) {
            result.put(entry.getKey(), BeanUtil.copyToList(entry.getValue(), ChatSessionVO.class));
        }
        return result;
    }

    @Override
    public List<MessageVO> queryBySessionId(String sessionId) {
        var token = this.authService.getToken();
        var userId = UserContext.getUser();
        var messageDTOS = this.agentCenterClient.queryBySessionId(Constant.AGENT_ID, userId, sessionId, token);
        return CollStreamUtil.toList(messageDTOS, messageDTO -> {
            var messageVO = BeanUtil.toBeanIgnoreError(messageDTO, MessageVO.class);
            messageVO.setType(MessageTypeEnum.valueOf(messageDTO.getType()));
            return messageVO;
        });
    }

    @Override
    public void deleteHistorySession(String sessionId) {
        var token = this.authService.getToken();
        var userId = UserContext.getUser();
        this.agentCenterClient.deleteHistorySession(Constant.AGENT_ID, userId, sessionId, token);
    }

    @Override
    public void updateTitle(String sessionId, String title) {
        var token = this.authService.getToken();
        var userId = UserContext.getUser();
        this.agentCenterClient.updateHistorySession(Constant.AGENT_ID, userId, sessionId, title, token);
    }

}