package com.example.demo.model;

import javax.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.LocalDate;

@Entity
@Table(name = "forecast_results")
@Data
@NoArgsConstructor
@AllArgsConstructor
public class ForecastResult {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    private LocalDate forecastDate; // The month being forecast

    private Integer predictedVolume;

    private Integer actualVolume; // Updated later

    private Integer lowerBound;

    private Integer upperBound;

    private String modelType; // ARIMA, LSTM, Prophet
}
