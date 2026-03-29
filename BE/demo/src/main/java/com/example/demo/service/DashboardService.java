package com.example.demo.service;

import com.example.demo.dto.DashboardStatsResponse;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestTemplate;

import java.util.Map;

@Service
public class DashboardService {

    private final RestTemplate restTemplate = new RestTemplate();
    private final String PYTHON_API_URL = "http://127.0.0.1:5000";

    public DashboardStatsResponse getStats(String claimType, String year) {
        try {
            String url = String.format("%s/dashboard/stats?claimType=%s&year=%s", PYTHON_API_URL, claimType, year);
            Map<String, Object> response = restTemplate.getForObject(url, Map.class);
            if (response != null) {
                return new DashboardStatsResponse(
                        (String) response.get("totalClaims"),
                        (String) response.get("totalCost"),
                        (String) response.get("highRiskCount"),
                        (String) response.get("accuracy"));
            }
        } catch (Exception e) {
            System.err.println("Error fetching dashboard stats: " + e.getMessage());
        }
        // Fallback mock
        return new DashboardStatsResponse("0", "$0M", "0", "0%");
    }
}
