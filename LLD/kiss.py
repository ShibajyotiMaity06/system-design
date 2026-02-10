"""KISS principle (Keep It Simple, Stupid) with meaning + bad vs good examples.

Run:
    python kiss.py
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List, Optional


def _title(text: str) -> None:
    print("\n" + "=" * 80)
    print(text)
    print("=" * 80)


def _subtitle(text: str) -> None:
    print("\n" + text)
    print("-" * len(text))


"""Meaning (KISS)

"Keep It Simple" means:
- prefer the simplest solution that solves the problem
- avoid clever code that is hard to read/maintain

Simple != sloppy:
- still handle edge cases
- still have clean naming and structure
"""


# ----------------------------------------------------------------------------
# Bad example: over-engineered parsing for a simple requirement
# Requirement: parse comma-separated integers like "1,2,3"
# ----------------------------------------------------------------------------


def parse_ints_bad(text: str) -> List[int]:
    # unnecessarily complex: manual state machine for a trivial split
    nums: List[int] = []
    current = ""
    i = 0
    while i < len(text):
        ch = text[i]
        if ch.isdigit() or (ch == "-" and current == ""):
            current += ch
        elif ch == ",":
            if current == "" or current == "-":
                raise ValueError("invalid integer")
            nums.append(int(current))
            current = ""
        elif ch.isspace():
            # ignore spaces
            pass
        else:
            raise ValueError(f"unexpected char: {ch}")
        i += 1
    if current:
        if current == "-":
            raise ValueError("invalid integer")
        nums.append(int(current))
    return nums


def parse_ints(text: str) -> List[int]:
    # simple, readable, still safe
    if not text.strip():
        return []
    parts = [p.strip() for p in text.split(",")]
    return [int(p) for p in parts if p != ""]


# ----------------------------------------------------------------------------
# Another KISS example: avoid unnecessary abstractions
# Requirement: find the first even number
# ----------------------------------------------------------------------------


@dataclass(frozen=True)
class EvenFinderBad:
    # unnecessary class/indirection for a 1-liner
    def find(self, nums: Iterable[int]) -> Optional[int]:
        for n in nums:
            if n % 2 == 0:
                return n
        return None


def first_even(nums: Iterable[int]) -> Optional[int]:
    for n in nums:
        if n % 2 == 0:
            return n
    return None


def demo() -> None:
    _title("KISS — Keep It Simple")

    _subtitle("Meaning")
    print(
        "Prefer the simplest solution that is easy to read and maintain.\n"
        "Avoid clever/over-engineered code when the requirement is simple."
    )

    text = " 1, 2, 3, -4 "
    _subtitle("Bad code: over-engineered parser")
    print("input =>", repr(text))
    print("output =>", parse_ints_bad(text))

    _subtitle("Good code: simple split + strip")
    print("input =>", repr(text))
    print("output =>", parse_ints(text))

    nums = [1, 3, 7, 10, 11]
    _subtitle("Bad code: unnecessary abstraction")
    print("first even =>", EvenFinderBad().find(nums))

    _subtitle("Good code: straightforward function")
    print("first even =>", first_even(nums))


def main() -> None:
    demo()


if __name__ == "__main__":
    main()