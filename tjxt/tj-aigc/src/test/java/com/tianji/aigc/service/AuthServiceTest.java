package com.tianji.aigc.service;

import jakarta.annotation.Resource;
import org.junit.jupiter.api.Test;
import org.springframework.boot.test.context.SpringBootTest;

import static org.junit.jupiter.api.Assertions.*;

@SpringBootTest
class AuthServiceTest {

    @Resource
    private AuthService authService;

    @Test
    void getToken() {
        var token = this.authService.getToken();
        System.out.println(token);
    }
}