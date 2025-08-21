# app/generators/utils.py
from __future__ import annotations
import ast
import inspect
import itertools
import math
import statistics
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple
from .config import EdgeCaseConfig

SAFE_BUILTINS = {
    'abs': abs, 'min': min, 'max': max, 'sum': sum, 'len': len,
    'range': range, 'enumerate': enumerate, 'sorted': sorted,
    'map': map, 'filter': filter, 'zip': zip, 'all': all, 'any': any,
    'round': round, 'isinstance': isinstance, 'print': print,
    'list': list, 'dict': dict, 'set': set, 'tuple': tuple,
    'int': int, 'float': float, 'str': str, 'bool': bool,
    'Exception': Exception, 'ValueError': ValueError, 'TypeError': TypeError,
}

SAFE_GLOBALS = {
    '__builtins__': SAFE_BUILTINS,
    'math': math,
    'statistics': statistics,
    'itertools': itertools,
}

@dataclass
class Param:
    name: str
    annotation: Optional[str]  # stringified type hint
    has_default: bool

@dataclass
class TestCase:
    inputs: Dict[str, Any]
    expected: Any = None
    expects_exception: Optional[str] = None  # exception class name


def parse_function(source_code: str, function_name: Optional[str] = None) -> Tuple[ast.FunctionDef, List[Param]]:
    """Return the ast.FunctionDef and a list of Params for the target function.
    If function_name is None, use the first top-level function.
    """
    module = ast.parse(source_code)
    funcs = [n for n in module.body if isinstance(n, ast.FunctionDef)]
    if not funcs:
        raise ValueError("No function definitions found in provided code.")
    func = None
    if function_name:
        for f in funcs:
            if f.name == function_name:
                func = f
                break
        if func is None:
            raise ValueError(f"Function '{function_name}' not found.")
    else:
        func = funcs[0]

    params: List[Param] = []
    defaults = list(func.args.defaults)
    default_offset = len(func.args.args) - len(defaults)

    for i, arg in enumerate(func.args.args):
        ann = ast.unparse(arg.annotation) if getattr(arg, "annotation", None) else None
        has_def = i >= default_offset
        params.append(Param(arg.arg, ann, has_def))

    # Note: skipping *args, kwonlyargs, and **kwargs for v1
    return func, params


def _basic_candidates_for_type(ann: Optional[str], name: str, config: EdgeCaseConfig = None) -> List[Any]:
    """Generate comprehensive edge case candidates for a given type annotation.
    
    Args:
        ann: Type annotation string (e.g., 'int', 'float', 'str', 'List[int]')
        name: Parameter name for semantic analysis
        config: Edge case configuration for controlling generation behavior
    
    Returns:
        List of test case values for the given type
    """
    if config is None:
        config = EdgeCaseConfig()
    
    # Ann is a string like 'int', 'float', 'str', 'List[int]', etc.
    # Heuristic defaults if annotation missing.
    if ann is None:
        # Guess based on name hints
        lname = name.lower()
        if any(k in lname for k in ("count", "idx", "n", "size", "len")):
            ann = 'int'
        elif any(k in lname for k in ("rate", "ratio", "score", "value", "amount")):
            ann = 'float'
        elif any(k in lname for k in ("flag", "is_", "has_", "enabled", "valid")):
            ann = 'bool'
        else:
            ann = 'str'

    a = ann.replace(' ', '')
    if a.startswith('Optional['):
        inner = a[len('Optional['):-1]
        return [None] + _basic_candidates_for_type(inner, name, config)

    if a in ('int', 'builtins.int'):
        return _generate_numeric_candidates(name, config, is_float=False)
    if a in ('float', 'builtins.float'):
        return _generate_numeric_candidates(name, config, is_float=True)
    if a in ('str', 'builtins.str'):
        return _generate_string_candidates(name, config)
    if a in ('bool', 'builtins.bool'):
        return [True, False]
    if a.startswith('List[') or a.startswith('list[') or a == 'list':
        return _generate_collection_candidates(name, config, list_type=True)
    if a.startswith('Tuple[') or a.startswith('tuple[') or a == 'tuple':
        return _generate_collection_candidates(name, config, list_type=False)
    if a.startswith('Dict[') or a.startswith('dict[') or a == 'dict':
        return _generate_dict_candidates(name, config)
    # Fallbacks
    return [0, 1, -1]


def _generate_numeric_candidates(name: str, config: EdgeCaseConfig, is_float: bool = False) -> List[Any]:
    """Generate comprehensive numeric edge cases."""
    candidates = []
    
    # Basic boundary values (always included)
    if is_float:
        candidates.extend([0.0, 1.0, -1.0, 1e-9, 1e9, math.pi])
    else:
        candidates.extend([0, 1, -1, 2**31 - 1, -(2**31), 42])
    
    # Mathematical function awareness
    lname = name.lower()
    if any(keyword in lname for keyword in ['sin', 'cos', 'tan', 'log', 'ln', 'sqrt', 'exp', 'pow']):
        candidates.extend([math.pi, math.e, 0.0, -1.0, 1.0])
        if is_float:
            candidates.extend([math.pi/2, math.pi/4, math.e/2])
    
    # Enhanced values based on intensity
    if config.intensity.value in ('high', 'comprehensive'):
        if is_float:
            # Floating point special values and precision
            candidates.extend([float('inf'), float('-inf'), 1e-15, 1e15])
            # Add NaN separately since it can't be compared with 'in'
            candidates.append(float('nan'))
            if config.mathematical_precision:
                candidates.extend([1.0 + 1e-16, 1.0 - 1e-16, 0.1 + 0.2])  # Precision issues
        else:
            # Integer boundary values
            candidates.extend([2**63 - 1, -(2**63), -0, 100, -100])
    
    # Special values
    if config.include_special_values:
        if is_float:
            candidates.extend([-0.0, 1.7976931348623157e+308, -1.7976931348623157e+308])  # Max/min float
        else:
            candidates.extend([-0, 1, -1])  # Special integer values
    
    return candidates


def _generate_string_candidates(name: str, config: EdgeCaseConfig) -> List[str]:
    """Generate comprehensive string edge cases."""
    candidates = []
    
    # Basic boundary values (always included)
    candidates.extend(["", "a", "   ", "hello", "world"])
    
    # Unicode coverage
    if config.unicode_coverage:
        candidates.extend([
            "🚀", "🌍", "🎯",  # Emoji
            "测试", "こんにちは", "안녕하세요",  # Different scripts
            "café", "naïve",  # Accented characters
            "αβγ", "абв", "中文",  # Greek, Cyrillic, Chinese
        ])
    
    # Special characters and patterns
    candidates.extend([
        " ", "\t", "\n", "\r",  # Whitespace
        "!", "@", "#", "$", "%", "^", "&", "*", "(", ")",  # Symbols
        "a" * 1000,  # Long string
    ])
    
    # Enhanced values based on intensity
    if config.intensity.value in ('high', 'comprehensive'):
        candidates.extend([
            "x" * 10000,  # Very long string
            "a" * 1,  # Single character
            "\0",  # Null character
            "\x00", "\x01", "\x7f",  # Control characters
            "a\nb\tc\rd",  # Mixed whitespace
        ])
        
        # String operation awareness
        if any(keyword in name.lower() for keyword in ['email', 'mail']):
            candidates.extend(["", "a", "test@example.com", "user@domain.co.uk"])
        if any(keyword in name.lower() for keyword in ['url', 'link', 'http']):
            candidates.extend(["", "a", "https://example.com", "http://localhost:8080"])
        if any(keyword in name.lower() for keyword in ['password', 'pwd', 'pass']):
            candidates.extend(["", "a", "short", "a" * 128, "Password123!"])
        if any(keyword in name.lower() for keyword in ['phone', 'tel', 'mobile']):
            candidates.extend(["", "a", "1234567890", "+1-555-123-4567"])
    
    return candidates


def _generate_collection_candidates(name: str, config: EdgeCaseConfig, list_type: bool = True) -> List[Any]:
    """Generate comprehensive collection edge cases."""
    candidates = []
    
    # Empty collections (always included)
    if list_type:
        candidates.extend([[], [1], [1, 2, 3]])
    else:
        candidates.extend([(), (1,), (1, 2)])
    
    # Enhanced values based on intensity
    if config.intensity.value in ('high', 'comprehensive'):
        # Boundary lengths
        if list_type:
            candidates.extend([list(range(1000)), [x for x in range(100)]])
        else:
            candidates.extend([tuple(range(1000)), tuple(range(100))])
        
        # Nested structures
        candidates.extend([[[1]], [1, [2, 3]], [1, 2, [3, [4]]]])
        if not list_type:
            candidates.extend([((1,),), (1, (2,)), (1, 2, (3, (4,)))])
    
    return candidates


def _generate_dict_candidates(name: str, config: EdgeCaseConfig) -> List[Any]:
    """Generate comprehensive dictionary edge cases."""
    candidates = []
    
    # Basic dictionaries (always included)
    candidates.extend([{}, {"a": 1}, {"k": 0, "v": 1}])
    
    # Enhanced values based on intensity
    if config.intensity.value in ('high', 'comprehensive'):
        # Large dictionaries
        candidates.extend([{str(i): i for i in range(100)}, {str(i): i for i in range(1000)}])
        
        # Nested dictionaries
        candidates.extend([
            {"nested": {"deep": {"value": 1}}},
            {"level1": {"level2": {"level3": {"level4": "deep"}}}},
        ])
        
        # Mixed key types
        candidates.extend([
            {1: "int", "1": "str", 1.0: "float"},
            {"key": "value", 123: 456, True: False},
        ])
    
    return candidates


def build_candidate_matrix(params: List[Param], config: EdgeCaseConfig = None) -> List[Dict[str, Any]]:
    """Build a matrix of test case candidates using enhanced edge case generation.
    
    Args:
        params: List of function parameters
        config: Edge case configuration for controlling generation behavior
    
    Returns:
        List of test case dictionaries with parameter names as keys
    """
    if config is None:
        config = EdgeCaseConfig()
    
    pools = []
    for p in params:
        candidates = _basic_candidates_for_type(p.annotation, p.name, config)
        pools.append(candidates)

    cases = []
    # Greedy sampling of cartesian product without exploding
    for combo in itertools.product(*pools):
        case = {params[i].name: combo[i] for i in range(len(params))}
        cases.append(case)
        if len(cases) >= config.get_case_count():
            break

    # Always ensure at least one boundary-ish case per numeric param
    for p in params:
        if (p.annotation or '').startswith(('int', 'float')) or p.name.lower() in ('n','count','idx','size','length'):
            extreme = {pp.name: (2**31 - 1 if pp.name==p.name else cases[0][pp.name]) for pp in params}
            if extreme not in cases:
                cases.append(extreme)
                if len(cases) >= config.get_case_count():
                    break
    
    # Prioritize boundary cases if configured
    if config.prioritize_boundary:
        cases = _prioritize_boundary_cases(cases, params, config)
    
    return cases


def _prioritize_boundary_cases(cases: List[Dict[str, Any]], params: List[Param], config: EdgeCaseConfig) -> List[Dict[str, Any]]:
    """Reorder cases to prioritize boundary and edge cases."""
    if not config.prioritize_boundary or len(cases) <= 5:
        return cases
    
    # Separate boundary cases from regular cases
    boundary_cases = []
    regular_cases = []
    
    for case in cases:
        is_boundary = False
        for param in params:
            value = case[param.name]
            if _is_boundary_value(value, param.annotation):
                is_boundary = True
                break
        if is_boundary:
            boundary_cases.append(case)
        else:
            regular_cases.append(case)
    
    # Put boundary cases first
    return boundary_cases + regular_cases


def _is_boundary_value(value: Any, annotation: Optional[str]) -> bool:
    """Check if a value is a boundary/edge case."""
    if annotation is None:
        annotation = 'str'
    
    a = annotation.replace(' ', '')
    
    if a in ('int', 'builtins.int'):
        return value in [0, 1, -1, 2**31 - 1, -(2**31), -0, 2**63 - 1, -(2**63)]
    elif a in ('float', 'builtins.float'):
        return value in [0.0, 1.0, -1.0, float('inf'), float('-inf'), float('nan'), math.pi, math.e]
    elif a in ('str', 'builtins.str'):
        return value in ["", "a", "   "] or len(value) > 100 or any(ord(c) > 127 for c in value)
    elif a.startswith('List[') or a.startswith('list[') or a == 'list':
        return value in [[], [1]] or len(value) > 100
    elif a.startswith('Tuple[') or a.startswith('tuple[') or a == 'tuple':
        return value in [(), (1,)] or len(value) > 100
    elif a.startswith('Dict[') or a.startswith('dict[') or a == 'dict':
        return value in [{}, {"a": 1}] or len(value) > 100
    
    return False


def safe_exec_function(source_code: str, func_name: str):
    """Exec the function in a constrained global namespace and return the function object."""
    # Compose a module-like namespace
    g = dict(SAFE_GLOBALS)
    l: Dict[str, Any] = {}
    exec(source_code, g, l)  # Note: not a true sandbox; for trusted code only
    fn = l.get(func_name) or g.get(func_name)
    if fn is None:
        # handle nested defs
        for v in l.values():
            import inspect as _inspect
            if _inspect.isfunction(v) and v.__name__ == func_name:
                fn = v
                break
    if fn is None:
        raise ValueError(f"Function '{func_name}' not materialized after exec.")
    return fn


def compute_expected(fn, inputs: Dict[str, Any]):
    try:
        out = fn(**inputs)
        return out, None
    except Exception as e:  # noqa: BLE001
        return None, e.__class__.__name__


def format_py_value(v: Any) -> str:
    if isinstance(v, float) and (abs(v) > 1e6 or abs(v) < 1e-6):
        return repr(float(v))
    return repr(v)
