# app/generators/config.py
from __future__ import annotations
from typing import List, Dict, Any
from enum import Enum


class EdgeCaseIntensity(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    COMPREHENSIVE = "comprehensive"


class EdgeCaseConfig:
    """Configuration for edge case generation strategies."""
    
    def __init__(
        self,
        intensity: str = "medium",
        max_cases: int = 25,
        unicode_coverage: bool = True,
        mathematical_precision: bool = True,
        prioritize_boundary: bool = True,
        include_special_values: bool = True
    ):
        self.intensity = EdgeCaseIntensity(intensity)
        self.max_cases = max_cases
        self.unicode_coverage = unicode_coverage
        self.mathematical_precision = mathematical_precision
        self.prioritize_boundary = prioritize_boundary
        self.include_special_values = include_special_values
    
    def get_case_count(self) -> int:
        """Get the number of test cases based on intensity level."""
        case_counts = {
            EdgeCaseIntensity.LOW: 5,
            EdgeCaseIntensity.MEDIUM: 10,
            EdgeCaseIntensity.HIGH: 15,
            EdgeCaseIntensity.COMPREHENSIVE: 20
        }
        return min(case_counts[self.intensity], self.max_cases)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert config to dictionary for serialization."""
        return {
            "intensity": self.intensity.value,
            "max_cases": self.max_cases,
            "unicode_coverage": self.unicode_coverage,
            "mathematical_precision": self.mathematical_precision,
            "prioritize_boundary": self.prioritize_boundary,
            "include_special_values": self.include_special_values
        }