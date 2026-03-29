package com.example.demo.dto;

import lombok.Data;
import java.time.LocalDate;

@Data
public class ClassificationRequest {
    private String claimId;
    private LocalDate claimDate;
    private String policyType;
    private Integer policyAge;
    private Double claimedAmount;
    private Integer customerAge;
    private String location;
    private String weatherCondition;
    private Integer previousClaims;
    private String submissionMode;
}
