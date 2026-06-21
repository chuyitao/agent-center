package com.tianji.aigc.service.impl;


import cn.hutool.core.bean.BeanUtil;
import cn.hutool.core.convert.Convert;
import cn.hutool.json.JSONUtil;
import com.tianji.aigc.constant.Constant;
import com.tianji.aigc.service.AuthService;
import com.tianji.aigc.service.ChatService;
import com.tianji.aigc.vo.ChatEventVO;
import com.tianji.common.utils.TokenContext;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Service;
import org.springframework.web.reactive.function.client.WebClient;
import reactor.core.publisher.Flux;

import java.util.Map;

@Slf4j
@Service
@RequiredArgsConstructor
public class ChatServiceImpl implements ChatService {

    /**
     * 聊天
     *
     * @param question  问题
     * @param sessionId 会话id
     * @return 回答内容
     */

    private final WebClient.Builder webClientBuilder;

    private final AuthService authService;

    @Value("${ac.gateway-url}")
    private String gatewayUrl;

    @Override
    public Flux<ChatEventVO> chat(String question, String sessionId) {
        // 构造请求体，包含用户问题、会话、用户 token、以及 agentId
        var requestBody = Map.of(
                "question", question,
                "sessionId", sessionId,
                "userToken", TokenContext.getToken(),
                "agentId", Constant.AGENT_ID
        );

        return webClientBuilder
                .baseUrl(gatewayUrl)
                .build()
                .post()
                .uri("/acs/chat")
                .contentType(MediaType.APPLICATION_JSON)
                .accept(MediaType.TEXT_EVENT_STREAM)
                .bodyValue(requestBody)
                .header(AUTHORIZATION_HEADER,authService.getToken())
                .retrieve()
                .bodyToFlux(String.class)
                .map(data-> JSONUtil.toBean(data,ChatEventVO.class));
    }

    /**
     * 文本对话
     *
     * @param question 问题
     * @return 回答
     */
    @Override
    public String chatText(String question) {
        var requestBody = Map.of(
                "question", question,
                "sessionId", "1", // 文本聊天无需会话记忆，随便写一个即可
                "userToken", "1", // 文本聊天无需用户token，随便写一个即可
                "agentId", Constant.TEXT_AGENT_ID
        );
        return webClientBuilder
                .baseUrl(this.gatewayUrl) // 通过 Nacos 自动发现
                .build()
                .post()
                .uri("/acs/chat")
                .contentType(MediaType.APPLICATION_JSON)
                .accept(MediaType.TEXT_EVENT_STREAM)
                .bodyValue(requestBody)
                .header(AUTHORIZATION_HEADER, authService.getToken())
                .retrieve()
                // 每次 SSE 推送都会被解析成字符串事件
                .bodyToFlux(String.class)
                // 将字符串转成业务对象
                .map(event -> JSONUtil.toBean(event, ChatEventVO.class))
                .filter(event -> event.getEventType() == 1001)
                .map(ChatEventVO::getEventData)
                .map(Convert::toStr)
                // 收集为 List<String>，然后拼接
                .collectList()
                // 将所有的数据拼接在一起
                .map(list -> String.join("", list))
                .block(); // 阻塞直到所有 SSE 事件收完并拼接成一个字符串
    }
}

























