package com.tianji.aigc.service.impl;

import cn.hutool.core.util.ObjectUtil;
import com.tianji.aigc.service.AuthService;
import com.tianji.api.client.ac.AgentCenterClient;
import com.tianji.api.dto.ac.AuthRequestDTO;
import lombok.RequiredArgsConstructor;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.stereotype.Service;

import java.time.Duration;

/**
 * AuthService 实现类
 *
 * 负责从 AgentCenter 平台获取访问 token，并将 token 缓存到 Redis，
 * 避免每次请求都重新获取 token，提高性能。
 *
 * 缓存策略：
 * - token 直接存入 Redis，通过设置 TTL 自动过期
 * - 在 token 官方有效期基础上减少 1 小时作为安全缓冲时间
 */
@Service
@RequiredArgsConstructor
public class AuthServiceImpl implements AuthService {

    /** 调用 AgentCenter 平台的 Feign 客户端 */
    private final AgentCenterClient agentCenterClient;

    /** Redis 操作客户端，用于缓存 token */
    private final StringRedisTemplate stringRedisTemplate;

    /** 应用的 appKey，从配置文件注入 */
    @Value("${ac.auth.app_key}")
    private String appKey;

    /** 应用的 appSecret，从配置文件注入 */
    @Value("${ac.auth.app_secret}")
    private String appSecret;

    /** Redis 存储 token 的 key */
    public static final String TOKEN_KEY = "AGENT-CENTER-TOKEN";

    /**
     * 获取访问 AgentCenter 所需的 token。
     *
     * 实现逻辑：
     * 1. 优先从 Redis 查询缓存的 token
     * 2. 若存在 token，则直接返回，提高性能
     * 3. 若不存在，则调用 AgentCenter 服务获取新的 token
     * 4. 将 token 写入 Redis，并设置过期时间（有效期 -1 小时）
     * 5. 返回新的 token
     *
     * @return 有效的 token 字符串
     */
    @Override
    public String getToken() {

        // 获取 Redis 字符串操作对象
        var ops = this.stringRedisTemplate.opsForValue();

        // 查询缓存的 token
        var cacheToken = ops.get(TOKEN_KEY);

        // 若 Redis 中存在 token，则直接返回
        if (ObjectUtil.isNotEmpty(cacheToken)) {
            return cacheToken;
        }

        // Redis 中没有 token，构建认证请求对象
        var authRequestDTO = AuthRequestDTO.builder()
                .app_key(appKey)
                .app_secret(appSecret)
                .build();

        // 调用 AgentCenter 平台获取 token
        var authDTO = this.agentCenterClient.auth(authRequestDTO);

        // 将 token 缓存到 Redis，设置过期时间（官方有效期 -1 小时作为缓冲）
        ops.set(
                TOKEN_KEY,
                authDTO.getToken(),
                Duration.ofHours(authDTO.getExpireHours() - 1)
        );

        // 返回新的 token
        return authDTO.getToken();
    }
}