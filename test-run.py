#!/usr/bin/env python3
"""Test harness for the Sudoku solver.
Runs solver on all public examples and reports PASS/FAIL with timing."""
import json
import os
import subprocess
import time
import shutil

EXAMPLES_DIR = os.path.join(os.path.dirname(__file__), "examples")
REFERENCE_DIR = os.path.join(EXAMPLES_DIR, "reference")
INPUT_DIR = os.path.join(EXAMPLES_DIR, "input")


def normalize_output(content):
    """Normalize output for comparison per RULES.txt."""
    # Remove BOM if present
    if content.startswith('\ufeff'):
        content = content[1:]
    # Normalize line endings to \n
    content = content.replace('\r\n', '\n').replace('\r', '\n')
    # Remove trailing whitespace (spaces, tabs, \v, \f) per line
    lines = content.split('\n')
    normalized_lines = []
    for line in lines:
        # Strip trailing whitespace characters
        stripped = line.rstrip(' \t\v\f')
        normalized_lines.append(stripped)
    # Remove empty lines at end
    while normalized_lines and normalized_lines[-1] == '':
        normalized_lines.pop()
    return '\n'.join(normalized_lines) + '\n' if normalized_lines else ''


def run_case(case_id, time_cap_ms):
    """Run a single test case and return (passed, time_ms, diff)."""
    input_file = os.path.join(INPUT_DIR, f"{case_id}.in")
    reference_file = os.path.join(REFERENCE_DIR, f"{case_id}.out")

    if not os.path.exists(input_file):
        return False, 0, f"Missing input file: {input_file}"

    if not os.path.exists(reference_file):
        return False, 0, f"Missing reference file: {reference_file}"

    # Create temp input/output dirs
    temp_dir = os.path.join(os.path.dirname(__file__), "temp_test")
    if os.path.exists(temp_dir):
        shutil.rmtree(temp_dir)
    os.makedirs(temp_dir)
    os.makedirs(os.path.join(temp_dir, "input"))
    os.makedirs(os.path.join(temp_dir, "output"))

    try:
        # Create temp directory structure with proper Windows paths
        temp_input = os.path.join(temp_dir, "input")
        temp_output = os.path.join(temp_dir, "output")
        os.makedirs(temp_input, exist_ok=True)
        os.makedirs(temp_output, exist_ok=True)
        
        # Copy input to temp (using Windows path format for grader compatibility)
        case_basename = f"{case_id}.in"
        shutil.copy(input_file, os.path.join(temp_input, case_basename))
        shutil.copy(os.path.join(os.path.dirname(__file__), "main.py"), 
                   os.path.join(temp_dir, "main.py"))

        # Run solver with working directory set to temp
        env = os.environ.copy()
        env['INPUT_DIR'] = temp_input
        env['OUTPUT_DIR'] = temp_output
        
        start = time.perf_counter()
        result = subprocess.run(
            ["python", "main.py"],
            cwd=temp_dir,
            capture_output=True,
            text=True,
            env=env,
            timeout=time_cap_ms / 1000.0 * 2  # Double the cap as safety
        )
        end = time.perf_counter()
        elapsed_ms = (end - start) * 1000

        if result.returncode != 0:
            return False, elapsed_ms, f"Solver failed with code {result.returncode}: {result.stderr}"

        # Read output
        output_file = os.path.join(temp_dir, "output", f"{case_id}.out")
        if not os.path.exists(output_file):
            return False, elapsed_ms, f"Output file not created: {output_file}"

        with open(output_file, 'r', encoding='utf-8') as f:
            output = f.read()

        # Read reference
        with open(reference_file, 'r', encoding='utf-8') as f:
            reference = f.read()

        # Compare
        output_norm = normalize_output(output)
        reference_norm = normalize_output(reference)

        if output_norm != reference_norm:
            # Find first difference
            min_len = min(len(output_norm), len(reference_norm))
            diff_pos = 0
            for i in range(min_len):
                if output_norm[i] != reference_norm[i]:
                    diff_pos = i
                    break
            else:
                diff_pos = min_len

            diff = f"Mismatch at position {diff_pos}:\n"
            diff += f"  Expected: {repr(reference_norm[max(0, diff_pos-20):diff_pos+60])}\n"
            diff += f"  Got:      {repr(output_norm[max(0, diff_pos-20):diff_pos+60])}"
            return False, elapsed_ms, diff

        # Check timing
        if elapsed_ms > time_cap_ms:
            return False, elapsed_ms, f"Time limit exceeded: {elapsed_ms:.2f}ms > {time_cap_ms}ms"

        return True, elapsed_ms, ""

    finally:
        # Cleanup
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)


def main():
    # Load manifest
    manifest_file = os.path.join(REFERENCE_DIR, "manifest.json")
    with open(manifest_file, 'r') as f:
        manifest = json.load(f)

    cases = manifest.get("cases", [])
    if not cases:
        print("No cases found in manifest")
        return

    print("=" * 70)
    print("SUDOKU SOLVER TEST RUN")
    print("=" * 70)
    print()

    all_passed = True
    timing_table = []

    for case in cases:
        case_id = case["id"]
        time_cap_ms = case["time_cap_ms"]

        passed, elapsed_ms, diff = run_case(case_id, time_cap_ms)
        status = "PASS" if passed else "FAIL"
        all_passed = all_passed and passed

        if passed:
            print(f"[{status}] {case_id}: {elapsed_ms:.2f}ms (limit: {time_cap_ms}ms)")
        else:
            print(f"[{status}] {case_id}: {elapsed_ms:.2f}ms")
            print(f"       {diff}")

        timing_table.append((case_id, elapsed_ms, time_cap_ms, passed))

    print()
    print("=" * 70)
    print("TIMING SUMMARY")
    print("=" * 70)
    for case_id, elapsed_ms, limit_ms, passed in timing_table:
        marker = " [OK]" if passed else " [FAIL]"
        print(f"  {case_id:20s} {elapsed_ms:7.2f}ms / {limit_ms:4d}ms{marker}")

    print()
    if all_passed:
        print("ALL CASES PASSED [OK]")
    else:
        print("SOME CASES FAILED [FAIL]")

    print()
    sys.exit(0 if all_passed else 1)


if __name__ == '__main__':
    import sys
    main()
