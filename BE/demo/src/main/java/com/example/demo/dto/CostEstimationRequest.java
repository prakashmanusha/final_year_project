package com.example.demo.dto;

import lombok.Data;

@Data
public class CostEstimationRequest {
    private String claimType;
    private Integer predictedCount;
    private Double avgClaimAmount;
    private Double inflationFactor;
    private Integer externalRiskFactor;
    private String estimationModel;

    // AI Model Parameters
    private String policyClass;
    private String cause;
    private String damage;
}
