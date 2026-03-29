package com.example.demo.controller;

import com.example.demo.dto.ClassificationRequest;
import com.example.demo.service.ClassificationService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.Map;

@RestController
@RequestMapping("/api/classification")
@CrossOrigin(origins = "http://localhost:3000")
public class ClassificationController {

    @Autowired
    private ClassificationService classificationService;

    @PostMapping("/predict")
    public ResponseEntity<Map<String, Object>> classifyClaim(@RequestBody ClassificationRequest request) {
        return ResponseEntity.ok(classificationService.classifyClaim(request));
    }
}
