package com.example.demo.controller;

import com.example.demo.dto.ForecastRequest;
import com.example.demo.model.ForecastResult;
import com.example.demo.service.ForecastingService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/forecasting")
@CrossOrigin(origins = "http://localhost:3000")
public class ForecastingController {

    @Autowired
    private ForecastingService forecastingService;

    @PostMapping("/generate")
    public ResponseEntity<List<ForecastResult>> generateForecast(@RequestBody ForecastRequest request) {
        return ResponseEntity.ok(forecastingService.generateForecast(request));
    }
}
