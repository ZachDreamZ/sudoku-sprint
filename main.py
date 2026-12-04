#!/usr/bin/env python3
"""Sudoku solver for the 64-grid Sudoku Sprint.
Reads from /input/<id>.in, writes to /output/<id>.out."""
import os
import sys


# Precompute peer lists for each cell (20 peers per cell)
def build_peers():
    peers = []
    for r in range(9):
        for c in range(9):
            idx = r * 9 + c
            peer_list = []
            # Same row
            for cc in range(9):
                if cc != c:
                    peer_list.append(r * 9 + cc)
            # Same column
            for rr in range(9):
                if rr != r:
                    peer_list.append(rr * 9 + c)
            # Same box
            br, bc = r // 3 * 3, c // 3 * 3
            for rr in range(br, br + 3):
                for cc in range(bc, bc + 3):
                    if rr != r or cc != c:
                        peer_list.append(rr * 9 + cc)
            peers.append(tuple(peer_list))
    return peers


PEERS = build_peers()


def solve_sudoku(grid_str):
    """Solve a single 9x9 Sudoku grid given as 81 digits (0=empty).
    Returns the solution as 81 digits, or None if no solution."""
    # Parse input grid
    cells = [0] * 81  # 0 = unassigned, digit 1-9 if assigned
    candidates = [0x1FF] * 81  # bits 0-8 represent digits 1-9

    for i, ch in enumerate(grid_str):
        d = ord(ch) - 48
        if 1 <= d <= 9:
            cells[i] = d
            candidates[i] = 1 << (d - 1)

    # Stack for propagation: list of assigned cell indices
    stack = list(range(81))

    # Forward checking with propagation
    while stack:
        idx = stack.pop()
        if cells[idx] == 0:
            continue

        digit_mask = 1 << (cells[idx] - 1)

        for peer in PEERS[idx]:
            if candidates[peer] & digit_mask:
                candidates[peer] &= ~digit_mask
                if candidates[peer] == 0:
                    return None  # contradiction
                if candidates[peer].bit_count() == 1 and cells[peer] == 0:
                    # Only one candidate left
                    d = candidates[peer].bit_length()
                    cells[peer] = d
                    stack.append(peer)

    # Check if solved
    if all(c != 0 for c in cells):
        return ''.join(str(d) for d in cells)

    # MRV branching search with deep copy for backtracking
    def search(cells_state, candidates_state):
        # Find unassigned cell with minimum candidates (MRV, deterministic tie-break)
        min_count = 10
        min_idx = -1
        for i in range(81):
            if cells_state[i] == 0:
                cnt = candidates_state[i].bit_count()
                if cnt < min_count:
                    min_count = cnt
                    min_idx = i
                    if cnt == 1:
                        break

        if min_idx == -1:
            return True  # solved

        # Try each candidate in ascending order (deterministic)
        mask = candidates_state[min_idx]
        while mask:
            d_bit = mask & -mask  # lowest set bit
            d = d_bit.bit_length()  # digit 1-9
            mask &= ~d_bit

            # Create deep copies for this branch
            new_cells = list(cells_state)
            new_candidates = list(candidates_state)

            # Assign the digit
            new_cells[min_idx] = d
            new_candidates[min_idx] = d_bit

            # Propagate
            stack = [min_idx]
            valid = True

            while stack and valid:
                cur = stack.pop()
                if new_cells[cur] == 0:
                    continue

                digit_mask = 1 << (new_cells[cur] - 1)

                for peer in PEERS[cur]:
                    if new_candidates[peer] & digit_mask:
                        new_candidates[peer] &= ~digit_mask
                        if new_candidates[peer] == 0:
                            valid = False
                            break
                        if new_candidates[peer].bit_count() == 1 and new_cells[peer] == 0:
                            d2 = new_candidates[peer].bit_length()
                            new_cells[peer] = d2
                            stack.append(peer)

            if valid:
                if search(new_cells, new_candidates):
                    # Copy result back
                    for i in range(81):
                        cells_state[i] = new_cells[i]
                        candidates_state[i] = new_candidates[i]
                    return True

        return False

    if search(cells, candidates):
        return ''.join(str(d) for d in cells)
    return None


def main():
    # Read input from INPUT_DIR env var or default to /input
    input_dir = os.environ.get("INPUT_DIR", "/input")
    output_dir = os.environ.get("OUTPUT_DIR", "/output")

    # Find the .in file
    in_file = None
    for fname in os.listdir(input_dir):
        if fname.endswith('.in'):
            in_file = os.path.join(input_dir, fname)
            break

    if in_file is None:
        sys.exit(1)

    # Read and parse
    with open(in_file, 'rb') as f:
        content = f.read()

    lines = content.splitlines()
    n = int(lines[0].decode('ascii'))
    grids = []
    for i in range(1, n + 1):
        grid_line = lines[i].decode('ascii')
        grids.append(grid_line.strip())

    # Solve all grids
    results = []
    for grid in grids:
        sol = solve_sudoku(grid)
        if sol is None:
            sys.exit(1)  # should not happen per spec
        results.append(sol)

    # Write output
    os.makedirs(output_dir, exist_ok=True)
    out_id = os.path.basename(in_file)[:-3]  # remove .in, keep <id>
    out_file = os.path.join(output_dir, out_id + '.out')

    with open(out_file, 'w') as f:
        for sol in results:
            f.write(sol + '\n')


if __name__ == '__main__':
    main()
