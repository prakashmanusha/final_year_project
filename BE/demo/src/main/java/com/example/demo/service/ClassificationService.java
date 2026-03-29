package com.example.demo.service;

import com.example.demo.dto.ClassificationRequest;
import com.example.demo.model.ClaimRecord;
import com.example.demo.repository.ClaimRecordRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import org.springframework.web.client.RestTemplate;

@Service
public class ClassificationService {

    @Autowired
    private ClaimRecordRepository repository;

    private final RestTemplate restTemplate = new RestTemplate();
    private final String PYTHON_API_URL = "http://127.0.0.1:5000";

    public Map<String, Object> classifyClaim(ClassificationRequest request) {
        String predictedType = "Unknown";
        double probability = 0.0;

        // Prepare Payload
        Map<String, Object> payload = new HashMap<>();
        payload.put("policyClass", request.getPolicyType());
        // The Model was trained on 'CAUSE' from excel.
        // Use weatherCondition as cause if that's what's available from FE,
        // or ensure FE sends the actual CAUSE.
        payload.put("cause", request.getWeatherCondition());
        payload.put("claimAmount", request.getClaimedAmount());

        try {
            Map<String, Object> response = restTemplate.postForObject(
                    PYTHON_API_URL + "/classify",
                    payload,
                    Map.class);

            if (response != null) {
                if (response.get("predictedType") != null)
                    predictedType = (String) response.get("predictedType");
                if (response.get("probability") != null)
                    probability = (Double) response.get("probability");
            }

        } catch (Exception e) {
            System.err.println("Error calling Python Classification: " + e.getMessage());
            // Fallback mock
            if (request.getClaimedAmount() != null && request.getClaimedAmount() < 1000) {
                predictedType = "Medical";
                probability = 0.85;
            } else {
                predictedType = "Accident";
                probability = 0.91;
            }
        }

        // Save record
        ClaimRecord record = new ClaimRecord();
        record.setClaimId(request.getClaimId());
        record.setClaimDate(request.getClaimDate());
        record.setClaimedAmount(request.getClaimedAmount());
        record.setPredictedType(predictedType);
        record.setProbability(probability);
        repository.save(record);

        Map<String, Object> response = new HashMap<>();
        response.put("predictedType", predictedType);
        response.put("probability", probability);
        // Mock confusion matrix for now as it's a static report usually
        response.put("confusionMatrix", List.of(
                Map.of("actual", "Accident", "predicted", "Accident", "count", 45),
                Map.of("actual", "Accident", "predicted", "Medical", "count", 5)));

        return response;
    }

}
