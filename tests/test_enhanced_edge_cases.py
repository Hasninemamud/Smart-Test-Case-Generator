# tests/test_enhanced_edge_cases.py
import math
import pytest
from app.generators.utils import _basic_candidates_for_type, build_candidate_matrix, parse_function
from app.generators.config import EdgeCaseConfig, EdgeCaseIntensity
from app.generators.python_gen import generate_pytest


class TestEnhancedNumericEdgeCases:
    """Test enhanced numeric edge case generation."""
    
    def test_integer_basic_candidates(self):
        """Test basic integer edge case generation."""
        config = EdgeCaseConfig(intensity="medium")
        candidates = _basic_candidates_for_type("int", "test_param", config)
        
        # Should include basic boundary values
        assert 0 in candidates
        assert 1 in candidates
        assert -1 in candidates
        assert 2**31 - 1 in candidates
        assert -(2**31) in candidates
        assert 42 in candidates
    
    def test_integer_high_intensity_candidates(self):
        """Test high intensity integer edge case generation."""
        config = EdgeCaseConfig(intensity="high")
        candidates = _basic_candidates_for_type("int", "test_param", config)
        
        # Should include enhanced boundary values
        assert 2**63 - 1 in candidates
        assert -(2**63) in candidates
        assert -0 in candidates
        assert 100 in candidates
        assert -100 in candidates
    
    def test_float_basic_candidates(self):
        """Test basic float edge case generation."""
        config = EdgeCaseConfig(intensity="medium")
        candidates = _basic_candidates_for_type("float", "test_param", config)
        
        # Should include basic boundary values
        assert 0.0 in candidates
        assert 1.0 in candidates
        assert -1.0 in candidates
        assert 1e-9 in candidates
        assert 1e9 in candidates
        import math
        assert math.pi in candidates
    
    def test_float_high_intensity_candidates(self):
        """Test high intensity float edge case generation."""
        config = EdgeCaseConfig(intensity="high")
        candidates = _basic_candidates_for_type("float", "test_param", config)
        
        # Should include special float values
        assert float('inf') in candidates
        assert float('-inf') in candidates
        # NaN needs special handling since it's not equal to itself
        nan_candidates = [c for c in candidates if isinstance(c, float) and math.isnan(c)]
        assert len(nan_candidates) > 0
        assert 1e-15 in candidates
        assert 1e15 in candidates
    
    def test_mathematical_function_awareness(self):
        """Test mathematical function parameter awareness."""
        config = EdgeCaseConfig(intensity="high")
        
        # Trigonometric function parameters
        sin_candidates = _basic_candidates_for_type("float", "sin_param", config)
        import math
        assert math.pi in sin_candidates
        assert math.e in sin_candidates
        assert 0.0 in sin_candidates
        assert -1.0 in sin_candidates
        assert 1.0 in sin_candidates
        assert math.pi/2 in sin_candidates
        assert math.pi/4 in sin_candidates
        assert math.e/2 in sin_candidates


class TestEnhancedStringEdgeCases:
    """Test enhanced string edge case generation."""
    
    def test_string_basic_candidates(self):
        """Test basic string edge case generation."""
        config = EdgeCaseConfig(intensity="medium")
        candidates = _basic_candidates_for_type("str", "test_param", config)
        
        # Should include basic boundary values
        assert "" in candidates
        assert "a" in candidates
        assert "   " in candidates
        assert "hello" in candidates
        assert "world" in candidates
    
    def test_string_unicode_coverage(self):
        """Test Unicode string edge case generation."""
        config = EdgeCaseConfig(intensity="medium", unicode_coverage=True)
        candidates = _basic_candidates_for_type("str", "test_param", config)
        
        # Should include Unicode characters
        assert "🚀" in candidates
        assert "🌍" in candidates
        assert "🎯" in candidates
        assert "测试" in candidates
        assert "こんにちは" in candidates
        assert "안녕하세요" in candidates
        assert "café" in candidates
        assert "naïve" in candidates
    
    def test_string_high_intensity_candidates(self):
        """Test high intensity string edge case generation."""
        config = EdgeCaseConfig(intensity="high")
        candidates = _basic_candidates_for_type("str", "test_param", config)
        
        # Should include enhanced string values
        assert "x" * 10000 in candidates  # Very long string
        assert "a" * 1 in candidates  # Single character
        assert "\0" in candidates  # Null character
        assert "\x00" in candidates  # Control character
        assert "\x01" in candidates  # Control character
        assert "\x7f" in candidates  # Control character
        assert "a\nb\tc\rd" in candidates  # Mixed whitespace
    
    def test_string_operation_awareness(self):
        """Test string operation parameter awareness."""
        config = EdgeCaseConfig(intensity="high")
        
        # Email parameter
        email_candidates = _basic_candidates_for_type("str", "email_param", config)
        assert "" in email_candidates
        assert "a" in email_candidates
        assert "test@example.com" in email_candidates
        assert "user@domain.co.uk" in email_candidates
        
        # URL parameter
        url_candidates = _basic_candidates_for_type("str", "url_param", config)
        assert "" in url_candidates
        assert "a" in url_candidates
        assert "https://example.com" in url_candidates
        assert "http://localhost:8080" in url_candidates
        
        # Password parameter
        pwd_candidates = _basic_candidates_for_type("str", "password_param", config)
        assert "" in pwd_candidates
        assert "a" in pwd_candidates
        assert "short" in pwd_candidates
        assert "a" * 128 in pwd_candidates
        assert "Password123!" in pwd_candidates


class TestEnhancedCollectionEdgeCases:
    """Test enhanced collection edge case generation."""
    
    def test_list_basic_candidates(self):
        """Test basic list edge case generation."""
        config = EdgeCaseConfig(intensity="medium")
        candidates = _basic_candidates_for_type("List[int]", "test_param", config)
        
        # Should include basic boundary values
        assert [] in candidates
        assert [1] in candidates
        assert [1, 2, 3] in candidates
    
    def test_list_high_intensity_candidates(self):
        """Test high intensity list edge case generation."""
        config = EdgeCaseConfig(intensity="high")
        candidates = _basic_candidates_for_type("List[int]", "test_param", config)
        
        # Should include enhanced list values
        assert list(range(1000)) in candidates
        assert list(range(100)) in candidates
        assert [[1]] in candidates  # Nested list
        assert [1, [2, 3]] in candidates  # Mixed nesting
        assert [1, 2, [3, [4]]] in candidates  # Deep nesting
    
    def test_tuple_basic_candidates(self):
        """Test basic tuple edge case generation."""
        config = EdgeCaseConfig(intensity="medium")
        candidates = _basic_candidates_for_type("Tuple[int, int]", "test_param", config)
        
        # Should include basic boundary values
        assert () in candidates
        assert (1,) in candidates
        assert (1, 2) in candidates
    
    def test_dict_basic_candidates(self):
        """Test basic dictionary edge case generation."""
        config = EdgeCaseConfig(intensity="medium")
        candidates = _basic_candidates_for_type("Dict[str, int]", "test_param", config)
        
        # Should include basic boundary values
        assert {} in candidates
        assert {"a": 1} in candidates
        assert {"k": 0, "v": 1} in candidates
    
    def test_dict_high_intensity_candidates(self):
        """Test high intensity dictionary edge case generation."""
        config = EdgeCaseConfig(intensity="high")
        candidates = _basic_candidates_for_type("Dict[str, int]", "test_param", config)
        
        # Should include enhanced dict values
        assert {str(i): i for i in range(100)} in candidates
        assert {str(i): i for i in range(1000)} in candidates
        assert {"nested": {"deep": {"value": 1}}} in candidates  # Nested dict
        assert {1: "int", "1": "str", 1.0: "float"} in candidates  # Mixed key types


class TestEdgeCaseConfig:
    """Test edge case configuration system."""
    
    def test_case_count_by_intensity(self):
        """Test case count based on intensity level."""
        low_config = EdgeCaseConfig(intensity="low")
        medium_config = EdgeCaseConfig(intensity="medium")
        high_config = EdgeCaseConfig(intensity="high")
        comprehensive_config = EdgeCaseConfig(intensity="comprehensive")
        
        assert low_config.get_case_count() == 5
        assert medium_config.get_case_count() == 10
        assert high_config.get_case_count() == 15
        assert comprehensive_config.get_case_count() == 20
    
    def test_config_serialization(self):
        """Test configuration serialization."""
        config = EdgeCaseConfig(
            intensity="high",
            max_cases=20,
            unicode_coverage=True,
            mathematical_precision=True,
            prioritize_boundary=True,
            include_special_values=True
        )
        
        config_dict = config.to_dict()
        assert config_dict["intensity"] == "high"
        assert config_dict["max_cases"] == 20
        assert config_dict["unicode_coverage"] is True
        assert config_dict["mathematical_precision"] is True
        assert config_dict["prioritize_boundary"] is True
        assert config_dict["include_special_values"] is True


class TestEnhancedTestGeneration:
    """Test enhanced test generation with edge cases."""
    
    def test_enhanced_pytest_generation(self):
        """Test enhanced pytest generation with edge cases."""
        source_code = """
def calculate_discount(price: float, discount_rate: float) -> float:
    '''Calculate discount price with validation.'''
    if price < 0:
        raise ValueError("Price cannot be negative")
    if discount_rate < 0 or discount_rate > 1:
        raise ValueError("Discount rate must be between 0 and 1")
    return price * (1 - discount_rate)
"""
        
        config = EdgeCaseConfig(intensity="high")
        result = generate_pytest(
            source_code=source_code,
            function_name="calculate_discount",
            exec_code=True,
            edge_case_config=config
        )
        
        # Should generate more test cases with enhanced edge cases
        assert len(result['cases']) >= 10
        
        # Should include boundary cases
        test_cases = result['cases']
        price_boundary_cases = [case for case in test_cases if case['inputs']['price'] in [0.0, -1.0, float('inf')]]
        assert len(price_boundary_cases) > 0
        
        # Should include discount rate boundary cases
        rate_boundary_cases = [case for case in test_cases if case['inputs']['discount_rate'] in [0.0, 1.0, -1.0, 1.5]]
        assert len(rate_boundary_cases) > 0
    
    def test_parameter_name_semantic_analysis(self):
        """Test parameter name semantic analysis for edge case generation."""
        source_code = """
def calculate_sin_value(angle: float) -> float:
    '''Calculate sine of an angle in radians.'''
    import math
    return math.sin(angle)
"""
        
        config = EdgeCaseConfig(intensity="high")
        result = generate_pytest(
            source_code=source_code,
            function_name="calculate_sin_value",
            exec_code=True,
            edge_case_config=config
        )
        
        # Should generate mathematical edge cases for angle parameter
        test_cases = result['cases']
        import math
        math_values = [case['inputs']['angle'] for case in test_cases if case['inputs']['angle'] in [math.pi, math.e, 0.0, -1.0, 1.0]]
        assert len(math_values) > 0


class TestBackwardCompatibility:
    """Test backward compatibility with existing functionality."""
    
    def test_default_config_maintains_behavior(self):
        """Test that default config maintains existing behavior."""
        # Test without explicit config
        candidates1 = _basic_candidates_for_type("int", "test_param")
        
        # Test with default config
        config = EdgeCaseConfig()
        candidates2 = _basic_candidates_for_type("int", "test_param", config)
        
        # Should produce similar results
        assert len(candidates1) > 0
        assert len(candidates2) > 0
        assert 0 in candidates2
        assert 1 in candidates2
        assert -1 in candidates2
    
    def test_build_candidate_matrix_backward_compatibility(self):
        """Test that build_candidate_matrix maintains backward compatibility."""
        source_code = """
def add_numbers(a: int, b: int) -> int:
    return a + b
"""
        
        func_node, params = parse_function(source_code, "add_numbers")
        
        # Test with old signature (should still work)
        cases1 = build_candidate_matrix(params)
        assert len(cases1) > 0
        
        # Test with new config
        config = EdgeCaseConfig(intensity="medium")
        cases2 = build_candidate_matrix(params, config)
        assert len(cases2) > 0
        assert len(cases2) >= config.get_case_count()


if __name__ == "__main__":
    pytest.main([__file__])