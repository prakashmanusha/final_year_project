package com.example.demo.controller;

import com.example.demo.dto.CostEstimationRequest;
import com.example.demo.dto.CostEstimationResponse;
import com.example.demo.service.CostEstimationService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/cost")
@CrossOrigin(origins = "http://localhost:3000")
public class CostEstimationController {

    @Autowired
    private CostEstimationService costEstimationService;

    @PostMapping("/estimate")
    public ResponseEntity<CostEstimationResponse> estimateCost(@RequestBody CostEstimationRequest request) {
        return ResponseEntity.ok(costEstimationService.estimateCost(request));
    }
}
