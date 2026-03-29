package com.example.demo.dto;

import lombok.AllArgsConstructor;
import lombok.Data;

@Data
@AllArgsConstructor
public class AuthResponse {
    private String token; // In real app, JWT. Here, just a string or mock.
    private String type; // Bearer
    private Long id;
    private String email;
    private String role;
}
