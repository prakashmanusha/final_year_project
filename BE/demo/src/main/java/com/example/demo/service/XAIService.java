package com.example.demo.service;

import org.springframework.stereotype.Service;
import org.springframework.web.client.RestTemplate;

import java.util.Map;

@Service
public class XAIService {

    private final RestTemplate restTemplate = new RestTemplate();
    private final String PYTHON_API_URL = "http://127.0.0.1:5000";

    public Map<String, Object> getGlobalExplanation(String modelType) {
        try {
            Map<String, Object> response = restTemplate.getForObject(
                    PYTHON_API_URL + "/xai/global/" + modelType,
                    Map.class);
            return response;
        } catch (Exception e) {
            System.err.println("Error getting global explanation: " + e.getMessage());
            throw e;
        }
    }

    public Map<String, Object> explainPrediction(Map<String, Object> request) {
        try {
            Map<String, Object> response = restTemplate.postForObject(
                    PYTHON_API_URL + "/xai/explain",
                    request,
                    Map.class);
            return response;
        } catch (Exception e) {
            System.err.println("Error explaining prediction: " + e.getMessage());
            throw e;
        }
    }
}
