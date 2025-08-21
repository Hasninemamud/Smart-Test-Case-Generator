# tests/test_python_gen.py
from app.generators.python_gen import generate_pytest

SAMPLE = """
def add(a: int, b: int = 0) -> int:
    return a + b
"""

def test_generates_pytest_file():
    result = generate_pytest(SAMPLE, function_name='add', exec_code=True, num_cases=6)
    code = result['test_code']
    assert 'def test_add_generated' in code
    assert 'assert add(' in code
    assert result['framework'] == 'pytest'
    assert len(result['cases']) >= 6
