# app/main.py
from __future__ import annotations
from fastapi import FastAPI, HTTPException
from fastapi.responses import PlainTextResponse
from fastapi.staticfiles import StaticFiles
from .schemas import GeneratePythonRequest, GenerateJSRequest, EdgeCaseConfig
from .generators.python_gen import generate_pytest
from .generators.js_gen import generate_jest
from .generators.config import EdgeCaseConfig as EdgeCaseConfigClass

app = FastAPI(title="Smart Test Case Generator")

# Define API endpoints BEFORE static files
@app.post("/generate/python")
async def generate_python(req: GeneratePythonRequest):
    try:
        # Convert Pydantic config to internal config class
        edge_case_config = None
        if req.edge_case_config:
            edge_case_config = EdgeCaseConfigClass(
                intensity=req.edge_case_config.intensity,
                max_cases=req.edge_case_config.max_cases,
                unicode_coverage=req.edge_case_config.unicode_coverage,
                mathematical_precision=req.edge_case_config.mathematical_precision,
                prioritize_boundary=req.edge_case_config.prioritize_boundary,
                include_special_values=req.edge_case_config.include_special_values
            )
        
        result = generate_pytest(
            source_code=req.source_code,
            function_name=req.function_name,
            exec_code=req.exec_code,
            num_cases=req.num_cases,
            edge_case_config=edge_case_config,
        )
        
        # Add config to response for transparency
        if req.edge_case_config:
            result['edge_case_config'] = req.edge_case_config.dict()
        
        return result
    except Exception as e:  # noqa: BLE001
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/generate/javascript")
async def generate_javascript(req: GenerateJSRequest):
    try:
        # Convert Pydantic config to internal config class
        edge_case_config = None
        if req.edge_case_config:
            edge_case_config = EdgeCaseConfigClass(
                intensity=req.edge_case_config.intensity,
                max_cases=req.edge_case_config.max_cases,
                unicode_coverage=req.edge_case_config.unicode_coverage,
                mathematical_precision=req.edge_case_config.mathematical_precision,
                prioritize_boundary=req.edge_case_config.prioritize_boundary,
                include_special_values=req.edge_case_config.include_special_values
            )
        
        result = generate_jest(
            source_code=req.source_code,
            function_name=req.function_name,
            num_cases=req.num_cases,
            edge_case_config=edge_case_config,
        )
        
        # Add config to response for transparency
        if req.edge_case_config:
            result['edge_case_config'] = req.edge_case_config.dict()
        
        return result
    except Exception as e:  # noqa: BLE001
        raise HTTPException(status_code=400, detail=str(e))

# Demo endpoints
@app.get("/demo/python", response_class=PlainTextResponse)
async def demo_python():
    return (
        "# Example: safe division with basic validation\n"
        "# Docstring semantics are optional; expected outputs are computed by execution when enabled.\n"
        "def safe_div(a: float, b: float) -> float:\n"
        "    \"\"\"Divide a by b.\n\n"
        "    Raises:\n"
        "        ZeroDivisionError: if b is 0\n"
        "        TypeError: if a or b is not numeric\n"
        "    \"\"\"\n"
        "    if not isinstance(a, (int, float)) or not isinstance(b, (int, float)):\n"
        "        raise TypeError(\"a and b must be numeric\")\n"
        "    return a / b\n"
    )

@app.get("/demo/javascript", response_class=PlainTextResponse)
async def demo_javascript():
    return (
        "// Example: clamp a number between min and max\n"
        "function clamp(x, minVal = 0, maxVal = 100) {\n"
        "  if (minVal > maxVal) throw new Error('minVal must be <= maxVal');\n"
        "  if (typeof x !== 'number') throw new TypeError('x must be a number');\n"
        "  return Math.min(Math.max(x, minVal), maxVal);\n"
        "}\n"
    )

# Mount static files AFTER defining API routes
app.mount("/", StaticFiles(directory="static", html=True), name="static")