package com.example.demo.dto;

import lombok.AllArgsConstructor;
import lombok.Data;
import java.util.List;

@Data
@AllArgsConstructor
public class CostEstimationResponse {
    private Double totalCost;
    private String riskLevel;
    private List<CostBreakdownItem> breakdown;

    @Data
    @AllArgsConstructor
    public static class CostBreakdownItem {
        private String type;
        private Double amount;
    }
}
