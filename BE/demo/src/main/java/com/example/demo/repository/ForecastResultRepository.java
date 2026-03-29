package com.example.demo.repository;

import com.example.demo.model.ForecastResult;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.time.LocalDate;
import java.util.List;

@Repository
public interface ForecastResultRepository extends JpaRepository<ForecastResult, Long> {
    List<ForecastResult> findByForecastDateBetween(LocalDate startDate, LocalDate endDate);
}
