# app/schemas.py
from __future__ import annotations
from pydantic import BaseModel
from typing import Optional, Any, Dict, List

class EdgeCaseConfig(BaseModel):
    intensity: str = "medium"
    max_cases: int = 15
    unicode_coverage: bool = True
    mathematical_precision: bool = True
    prioritize_boundary: bool = True
    include_special_values: bool = True

class GeneratePythonRequest(BaseModel):
    source_code: str
    function_name: Optional[str] = None
    exec_code: bool = True
    num_cases: int = 6
    edge_case_config: Optional[EdgeCaseConfig] = None

class GenerateJSRequest(BaseModel):
    source_code: str
    function_name: Optional[str] = None
    num_cases: int = 6
    edge_case_config: Optional[EdgeCaseConfig] = None

class GenerateResponse(BaseModel):
    framework: str
    function_name: str
    test_code: str
    cases: List[Dict[str, Any]]
    edge_case_config: Optional[EdgeCaseConfig] = None
