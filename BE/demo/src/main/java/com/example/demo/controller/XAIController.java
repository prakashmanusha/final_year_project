package com.example.demo.controller;

import com.example.demo.service.XAIService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.client.RestTemplate;

import java.util.Map;

@RestController
@RequestMapping("/api/xai")
@CrossOrigin(origins = "http://localhost:3000")
public class XAIController {

    @Autowired
    private XAIService xaiService;

    private final RestTemplate restTemplate = new RestTemplate();
    private final String PYTHON_API_URL = "http://127.0.0.1:5000";

    @GetMapping("/global/{modelType}")
    public Map<String, Object> getGlobalExplanation(@PathVariable String modelType) {
        return xaiService.getGlobalExplanation(modelType);
    }

    @PostMapping("/explain")
    public Map<String, Object> explainPrediction(@RequestBody Map<String, Object> request) {
        return xaiService.explainPrediction(request);
    }

    @GetMapping("/confusion-matrix")
    public Map<String, Object> getConfusionMatrix() {
        try {
            Map<String, Object> response = restTemplate.getForObject(
                    PYTHON_API_URL + "/model/confusion-matrix", Map.class);
            return response;
        } catch (Exception e) {
            return Map.of("error", e.getMessage());
        }
    }
}
