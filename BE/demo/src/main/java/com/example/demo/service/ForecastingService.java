package com.example.demo.service;

import com.example.demo.dto.ForecastRequest;
import com.example.demo.model.ForecastResult;
import com.example.demo.repository.ForecastResultRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;
import java.util.Random;
import java.util.Map;
import java.util.HashMap;
import org.springframework.web.client.RestTemplate;

@Service
public class ForecastingService {

    @Autowired
    private ForecastResultRepository repository;

    private final RestTemplate restTemplate = new RestTemplate();
    private final String PYTHON_API_URL = "http://127.0.0.1:5000";

    public List<ForecastResult> generateForecast(ForecastRequest request) {
        List<ForecastResult> results = new ArrayList<>();

        if (request.getStartMonth() == null || request.getStartMonth().trim().isEmpty()) {
            request.setStartMonth("2024-07");
        }
        if (request.getEndMonth() == null || request.getEndMonth().trim().isEmpty()) {
            request.setEndMonth("2025-06");
        }

        // Calculate actual months between start and end month
        int months = 6; // default
        try {
            java.time.format.DateTimeFormatter formatter = java.time.format.DateTimeFormatter.ofPattern("yyyy-MM");
            java.time.YearMonth start = java.time.YearMonth.parse(request.getStartMonth(), formatter);
            java.time.YearMonth end = java.time.YearMonth.parse(request.getEndMonth(), formatter);
            
            if (start.isAfter(end)) {
                java.time.YearMonth temp = start;
                start = end;
                end = temp;
                request.setStartMonth(start.toString());
                request.setEndMonth(end.toString());
            }

            months = (int) start.until(end, java.time.temporal.ChronoUnit.MONTHS) + 1;
            if (months < 1) months = 1;
            if (months > 120) months = 120; // 10 years max
        } catch (Exception e) {
            System.err.println("Error parsing dates, falling back to 6 months: " + e.getMessage());
        }

        // Prepare Payload with claim type
        Map<String, Object> payload = new HashMap<>();
        payload.put("months", months);
        payload.put("modelType", request.getModelType());
        payload.put("claimType", request.getClaimType()); // Pass claim type to Python

        try {
            List<Map<String, Object>> pythonResults = restTemplate.postForObject(
                    PYTHON_API_URL + "/forecast",
                    payload,
                    List.class);

            LocalDate startDate = LocalDate.parse(request.getStartMonth() + "-01");

            if (pythonResults != null) {
                for (int i = 0; i < pythonResults.size(); i++) {
                    Map<String, Object> item = pythonResults.get(i);
                    ForecastResult result = new ForecastResult();
                    result.setForecastDate(startDate.plusMonths(i));
                    result.setModelType(request.getModelType());

                    // Python returns simple predicted volume using Linear Regression now
                    Integer volume = (Integer) item.get("predictedVolume");
                    result.setPredictedVolume(volume);
                    
                    // Create a +/- 5% confidence bound dynamically scaling with volume
                    int margin = (int) (volume * 0.05);
                    if (margin < 10) margin = 10;
                    
                    result.setLowerBound(volume - margin);
                    result.setUpperBound(volume + margin);

                    results.add(result);
                }
            }

        } catch (Exception e) {
            System.err.println("Error calling Python Forecast: " + e.getMessage());
            // Fallback to Mock if Python fails
            return generateMockForecast(request);
        }

        return results;
    }

    private List<ForecastResult> generateMockForecast(ForecastRequest request) {
        List<ForecastResult> results = new ArrayList<>();
        LocalDate startDate = LocalDate.parse(request.getStartMonth() + "-01");
        Random rand = new Random();
        for (int i = 0; i < 6; i++) {
            ForecastResult result = new ForecastResult();
            result.setForecastDate(startDate.plusMonths(i));
            result.setModelType(request.getModelType());
            int baseVal = 400 + rand.nextInt(100);
            result.setPredictedVolume(baseVal);
            result.setLowerBound(baseVal - 30);
            result.setUpperBound(baseVal + 30);
            results.add(result);
        }
        return results;
    }
}
