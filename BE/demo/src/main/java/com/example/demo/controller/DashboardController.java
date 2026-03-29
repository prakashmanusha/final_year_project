package com.example.demo.controller;

import com.example.demo.dto.DashboardStatsResponse;
import com.example.demo.service.DashboardService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.CrossOrigin;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.client.RestTemplate;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/dashboard")
@CrossOrigin(origins = "http://localhost:3000")
public class DashboardController {

    @Autowired
    private DashboardService dashboardService;

    private final RestTemplate restTemplate = new RestTemplate();
    private final String PYTHON_API_URL = "http://127.0.0.1:5000";

    @GetMapping("/stats")
    public ResponseEntity<DashboardStatsResponse> getStats(
            @org.springframework.web.bind.annotation.RequestParam(required = false, defaultValue = "All Types") String claimType,
            @org.springframework.web.bind.annotation.RequestParam(required = false, defaultValue = "All Time") String year) {
        return ResponseEntity.ok(dashboardService.getStats(claimType, year));
    }

    @GetMapping("/chart/forecast")
    public ResponseEntity<List<Map<String, Object>>> getForecastChart(
            @org.springframework.web.bind.annotation.RequestParam(required = false, defaultValue = "All Types") String claimType,
            @org.springframework.web.bind.annotation.RequestParam(required = false, defaultValue = "All Time") String year) {
        try {
            String url = String.format("%s/dashboard/forecast_summary?claimType=%s&year=%s", PYTHON_API_URL, claimType, year);
            List<Map<String, Object>> results = restTemplate.getForObject(url, List.class);
            return ResponseEntity.ok(results);
        } catch (Exception e) {
            return ResponseEntity.ok(List.of());
        }
    }

    @GetMapping("/chart/distribution")
    public ResponseEntity<List<Map<String, Object>>> getDistributionChart(
            @org.springframework.web.bind.annotation.RequestParam(required = false, defaultValue = "All Types") String claimType,
            @org.springframework.web.bind.annotation.RequestParam(required = false, defaultValue = "All Time") String year) {
        try {
            String url = String.format("%s/dashboard/stats?claimType=%s&year=%s", PYTHON_API_URL, claimType, year);
            Map<String, Object> response = restTemplate.getForObject(url, Map.class);
            if (response != null && response.get("distribution") != null) {
                return ResponseEntity.ok((List<Map<String, Object>>) response.get("distribution"));
            }
        } catch (Exception e) {
            System.err.println("Error fetching distribution chart: " + e.getMessage());
        }
        return ResponseEntity.ok(List.of());
    }
}
