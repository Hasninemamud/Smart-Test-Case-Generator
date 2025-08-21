# app/demo_samples/math_utils.py

def safe_div(a: float, b: float) -> float:
    """Divide a by b.

    Raises:
        ZeroDivisionError: if b == 0
        TypeError: if a or b is not numeric
    """
    if not isinstance(a, (int, float)) or not isinstance(b, (int, float)):
        raise TypeError("a and b must be numeric")
    return a / b

def clamp(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    """Clamp x into [lo, hi]."""
    if lo > hi:
        raise ValueError("lo must be <= hi")
    if not isinstance(x, (int, float)):
        raise TypeError("x must be numeric")
    return max(lo, min(hi, x))
