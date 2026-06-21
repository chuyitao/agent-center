package com.tianji.aigc.config;

import org.springframework.cloud.client.loadbalancer.LoadBalanced;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.web.reactive.function.client.WebClient;

@Configuration
public class WebClientConfig {

    @Bean
    @LoadBalanced // 开启负载均衡，从nacos中查询服务器
    public WebClient.Builder loadBalancedWebClientBuilder() {
        return WebClient.builder();
    }
}