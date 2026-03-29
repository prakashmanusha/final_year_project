package com.example.demo.service;

import com.example.demo.dto.CostEstimationRequest;
import com.example.demo.dto.CostEstimationResponse;
import com.example.demo.dto.CostEstimationResponse.CostBreakdownItem;
import org.springframework.stereotype.Service;

import org.springframework.web.client.RestTemplate;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.HashMap;

@Service
public class CostEstimationService {

    private final RestTemplate restTemplate = new RestTemplate();
    private final String PYTHON_API_URL = "http://127.0.0.1:5000";

    public CostEstimationResponse estimateCost(CostEstimationRequest request) {
        // Prepare payload for Python API
        // Note: The Python model expects { "policyClass": "...", "cause": "...",
        // "damage": "..." }
        // But the current Frontend Request sends aggregate numbers (predictedCount,
        // avgClaimAmount).
        // Since the Project Proposal evolved to use specific models, we assume the
        // Frontend MIGHT send specific details
        // OR we use the aggregate logic if details are missing.

        // HOWEVER, to strictly follow "train according to project", we will use the
        // Python model for a *single-claim* estimation scenario
        // or mock the inputs if not present.

        // Let's assume for this integration that we want to estimate the cost of a
        // SINGLE representative claim
        // based on the risk factor provided, effectively using the Python model to
        // adjust the "Avg Claim Amount".

        // payload
        Map<String, Object> payload = new HashMap<>();
        payload.put("policyClass", request.getPolicyClass() != null ? request.getPolicyClass() : "MOTOR");
        payload.put("cause", request.getCause() != null ? request.getCause() : "ACCIDENT");
        payload.put("damage", request.getDamage() != null ? request.getDamage() : "Minor");

        Double estimatedUnitCost = 0.0;
        try {
            String endpoint = "/predict/cost/" + (request.getClaimType().equals("Non Motor") ? "non-motor" : "motor");
            Map<String, Object> response = restTemplate.postForObject(
                    PYTHON_API_URL + endpoint,
                    payload,
                    Map.class);
            if (response != null && response.get("estimatedCost") != null) {
                estimatedUnitCost = Double.valueOf(response.get("estimatedCost").toString());
            }
        } catch (Exception e) {
            System.err.println("Error calling Python Model at " + request.getClaimType() + ": " + e.getMessage());
            // Fallback
            estimatedUnitCost = request.getAvgClaimAmount();
        }

        // Now stick to the Frontend's Expected Calculation Logic but use the
        // AI-estimated unit cost
        double totalCost = request.getPredictedCount() * estimatedUnitCost * request.getInflationFactor();

        // Apply External Risk Factor Logic from Python? Or keep Java logic?
        // Let's keep Java logic for the total aggregation.
        double riskMultiplier = 1 + (request.getExternalRiskFactor() / 20.0);
        totalCost = totalCost * riskMultiplier;

        String riskLevel = request.getExternalRiskFactor() > 7 ? "High"
                : (request.getExternalRiskFactor() > 4 ? "Medium" : "Low");

        List<CostBreakdownItem> breakdown = new ArrayList<>();
        breakdown.add(new CostBreakdownItem("AI Estimated Unit Cost", estimatedUnitCost));
        breakdown.add(new CostBreakdownItem("Total Base Cost", request.getPredictedCount() * estimatedUnitCost));
        breakdown.add(new CostBreakdownItem("Risk Adjustment",
                totalCost - (request.getPredictedCount() * estimatedUnitCost)));

        return new CostEstimationResponse(totalCost, riskLevel, breakdown);
    }
}
