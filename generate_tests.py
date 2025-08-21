# generate_tests.py
from __future__ import annotations
import argparse
from pathlib import Path
from app.generators.python_gen import generate_pytest
from app.generators.config import EdgeCaseConfig


def main():
    p = argparse.ArgumentParser(description="Smart Test Case Generator (CLI)")
    p.add_argument('--from-file', required=True, help='Path to a Python file containing the function')
    p.add_argument('--func', required=False, help='Function name (default: first function in file)')
    p.add_argument('--out', required=True, help='Where to write the generated pytest file')
    p.add_argument('--execute', action='store_true', help='Execute code to compute expected outputs')
    p.add_argument('--num-cases', type=int, default=6)
    p.add_argument('--edge-case-intensity', choices=['low', 'medium', 'high', 'comprehensive'],
                   default='medium', help='Edge case generation intensity level')
    p.add_argument('--max-cases', type=int, default=15, help='Maximum number of test cases to generate')
    p.add_argument('--unicode-coverage', action='store_true', default=True,
                   help='Include Unicode characters in string edge cases')
    p.add_argument('--mathematical-precision', action='store_true', default=True,
                   help='Include mathematical precision edge cases for floating point')
    p.add_argument('--prioritize-boundary', action='store_true', default=True,
                   help='Prioritize boundary cases in test generation')
    p.add_argument('--include-special-values', action='store_true', default=True,
                   help='Include special values like NaN, Infinity, etc.')
    args = p.parse_args()

    # Create edge case configuration
    edge_case_config = EdgeCaseConfig(
        intensity=args.edge_case_intensity,
        max_cases=max(args.num_cases, args.max_cases),
        unicode_coverage=args.unicode_coverage,
        mathematical_precision=args.mathematical_precision,
        prioritize_boundary=args.prioritize_boundary,
        include_special_values=args.include_special_values
    )

    source = Path(args.from_file).read_text(encoding='utf-8')
    result = generate_pytest(
        source,
        function_name=args.func,
        exec_code=args.execute,
        num_cases=args.num_cases,
        edge_case_config=edge_case_config
    )

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(result['test_code'], encoding='utf-8')

    print(f"✅ Wrote {out_path} ({len(result['cases'])} cases)")
    print(f"   Edge case config: {args.edge_case_intensity} intensity, {args.max_cases} max cases")


if __name__ == '__main__':
    main()
