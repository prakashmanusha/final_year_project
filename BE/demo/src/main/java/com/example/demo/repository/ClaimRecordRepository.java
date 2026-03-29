package com.example.demo.repository;

import com.example.demo.model.ClaimRecord;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

@Repository
public interface ClaimRecordRepository extends JpaRepository<ClaimRecord, Long> {
}
