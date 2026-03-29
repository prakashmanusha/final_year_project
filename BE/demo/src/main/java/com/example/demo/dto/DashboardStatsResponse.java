package com.example.demo.dto;

import lombok.AllArgsConstructor;
import lombok.Data;

@Data
@AllArgsConstructor
public class DashboardStatsResponse {
    private String totalPredictedClaims;
    private String estTotalClaimCost;
    private String highRiskClaims;
    private String modelAccuracy;
}
