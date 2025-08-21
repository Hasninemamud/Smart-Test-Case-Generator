# Smart Test Case Generator ✅

Turn a pasted function into 5+ smart unit tests automatically with **enhanced edge case detection**.

## Why?
Testing is essential but time-consuming. This tool automates the first 80% (happy + edge paths), giving you a runnable baseline you can extend.

## Features
- Python → Pytest with **computed expected outputs** (optional execution)
- JavaScript → Jest skeletons
- FastAPI HTTP API + Minimal UI + CLI
- **Enhanced Edge Case Generation** with configurable intensity levels
- **Domain-aware test generation** for mathematical and string functions
- **Unicode and mathematical precision support**
- **Boundary value analysis** and special value detection

## Enhanced Edge Cases
- **Numeric**: Boundary values, mathematical extremes, special values (NaN, Infinity)
- **String**: Unicode coverage, boundary lengths, format patterns, operation awareness
- **Collections**: Empty collections, boundary lengths, nested structures
- **Configurable**: Intensity levels (low, medium, high, comprehensive) with flexible options

## Install
```bash
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Run the server
```bash
uvicorn app.main:app --reload
```
Open http://localhost:8000

## API
- `POST /generate/python` — body: `{source_code, function_name?, exec_code?, num_cases?, edge_case_config?}`
- `POST /generate/javascript` — body: `{source_code, function_name?, num_cases?, edge_case_config?}`

### Enhanced API Example
```json
{
  "source_code": "def calculate_discount(price: float, discount_rate: float) -> float: ...",
  "function_name": "calculate_discount",
  "exec_code": true,
  "num_cases": 10,
  "edge_case_config": {
    "intensity": "high",
    "max_cases": 20,
    "unicode_coverage": true,
    "mathematical_precision": true,
    "prioritize_boundary": true,
    "include_special_values": true
  }
}
```

## CLI
```bash
# Basic usage (backward compatible)
python generate_tests.py --from-file path/to/your.py --func your_func --out tests/test_your_func.py --execute

# Enhanced usage with edge case configuration
python generate_tests.py \
    --from-file path/to/your.py \
    --func your_func \
    --out tests/test_your_func.py \
    --execute \
    --edge-case-intensity high \
    --max-cases 20 \
    --unicode-coverage \
    --mathematical-precision \
    --prioritize-boundary \
    --include-special-values
```

## Security
`exec_code=true` executes your function to compute expected outputs. Only use this on trusted code. For untrusted code, use `exec_code=false` and fill expectations manually.

## Demo
Run the enhanced demo to see edge case generation in action:
```bash
python demo_enhanced_edge_cases.py
```

## Testing
Run the comprehensive test suite:
```bash
python -m pytest tests/test_enhanced_edge_cases.py -v
```

## Configuration Options

### Edge Case Intensity Levels
- **low**: Basic edge cases only (5 cases)
- **medium**: Balanced coverage (10 cases)
- **high**: Comprehensive coverage (15 cases)
- **comprehensive**: Maximum coverage (25 cases)

### Configuration Parameters
- `intensity`: Edge case generation intensity
- `max_cases`: Maximum number of test cases
- `unicode_coverage`: Include Unicode characters in string tests
- `mathematical_precision`: Include mathematical precision edge cases
- `prioritize_boundary`: Prioritize boundary value cases
- `include_special_values`: Include special values like NaN, Infinity

## Examples

### Mathematical Function
```python
def calculate_sin_value(angle: float) -> float:
    import math
    return math.sin(angle)
```

**Enhanced Test Cases Include:**
- `angle=0.0`, `angle=math.pi`, `angle=math.pi/2`
- `angle=float('inf')`, `angle=float('-inf')`
- `angle=math.e`, `angle=-1.0`, `angle=1.0`

### String Validation
```python
def validate_email(email: str) -> bool:
    return '@' in email and '.' in email.split('@')[-1]
```

**Enhanced Test Cases Include:**
- `email=''`, `email='a'`, `email='test@example.com'`
- `email='🚀'`, `email='测试'`, `email='🌍'`
- `email='   '`, `email='a@b.c'`

## Backward Compatibility
All existing APIs and usage patterns remain fully backward compatible. Your existing code will continue to work without any changes.

## Documentation
- [Enhanced Edge Cases Guide](ENHANCED_EDGE_CASES_GUIDE.md) - Detailed usage guide
- [Focused Enhancement Plan](focused_enhancement_plan.md) - Technical implementation details

## Limitations & Next steps
- v1 ignores `*args`, `**kwargs`, and complex generics.
- JS path does not auto-compute expected outputs yet.
- Future: property-based strategies per type hints, docstring example parsing, pairwise combinatorial generation, machine learning-based edge case prediction.
