package com.example.demo.model;

import javax.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.LocalDate;

@Entity
@Table(name = "claim_records")
@Data
@NoArgsConstructor
@AllArgsConstructor
public class ClaimRecord {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    private String claimId; // External ID like CLM-2024-...

    private LocalDate claimDate;

    private String policyType;

    private Integer policyAge;

    private Double claimedAmount;

    private Integer customerAge;

    private String location;

    private String weatherCondition;

    private Integer previousClaims;

    private String submissionMode;

    // Classification Results
    private String predictedType;
    private Double probability;
}
