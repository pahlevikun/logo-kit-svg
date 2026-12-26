#!/usr/bin/env python3
"""Exhaustively check the real foldable set validator over bounded ratio classes."""
import argparse
from copy import deepcopy
from itertools import combinations_with_replacement
from fractions import Fraction

from verify_release import CONTRACTS, check_group

REPRESENTATIVES = (
    (1600, 1600), (1920, 1440), (1440, 1920), (1200, 1920),
    (1920, 1200), (1920, 1080), (1080, 1920), (1920, 960), (800, 800),
)
REQUIRED = {Fraction(1), Fraction(4, 3), Fraction(5, 8)}


def expected(case):
    if not 3 <= len(case) <= 8 or any(size in REPRESENTATIVES[-2:] for size in case):
        return False
    return REQUIRED <= {Fraction(w, h) for w, h in case}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mutate", action="store_true", help="Remove the outer coverage rule for a negative control")
    args = parser.parse_args()
    profile = deepcopy(CONTRACTS["image_profiles"]["play-foldable"])
    if args.mutate:
        profile["coverage"].pop()
    cases = 0
    for count in range(10):
        for case in combinations_with_replacement(REPRESENTATIVES, count):
            try:
                check_group(profile, case)
                actual = True
            except ValueError:
                actual = False
            if actual != expected(case):
                raise SystemExit(f"Counterexample: {case}, validator accepted={actual}, expected={expected(case)}")
            cases += 1
    print(f"Checked {cases} foldable screenshot multisets. No counterexample within bounds.")


if __name__ == "__main__":
    main()
