package com.example.demo.dto;

import lombok.Data;

@Data
public class ForecastRequest {
    private String startMonth;
    private String endMonth;
    private String claimType;
    private String region;
    private String modelType; // ARIMA, LSTM, Prophet
    private Boolean externalFactors;
    private Integer confidenceInterval;
}
