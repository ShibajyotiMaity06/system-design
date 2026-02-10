"""DRY principle (Don't Repeat Yourself) with meaning + bad vs good examples.

Run:
    python dry.py
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List


def _title(text: str) -> None:
    print("\n" + "=" * 80)
    print(text)
    print("=" * 80)


def _subtitle(text: str) -> None:
    print("\n" + text)
    print("-" * len(text))


"""Meaning (DRY)

"Don't Repeat Yourself" means:
- avoid duplicating knowledge/logic in multiple places
- keep a single source of truth

Important nuance:
- DRY is not just "don't copy/paste".
- DRY means "one concept lives in one place".
"""


# ----------------------------------------------------------------------------
# Bad example: duplicated validation / duplicated formatting
# ----------------------------------------------------------------------------


@dataclass(frozen=True)
class User:
    name: str
    age: int


def register_user_bad(name: str, age: int) -> User:
    # validation logic copied here
    if not name or len(name.strip()) < 2:
        raise ValueError("name must have at least 2 characters")
    if age < 18:
        raise ValueError("age must be >= 18")
    return User(name.strip(), age)


def update_user_bad(existing: User, name: str, age: int) -> User:
    # the same validation logic is duplicated again
    if not name or len(name.strip()) < 2:
        raise ValueError("name must have at least 2 characters")
    if age < 18:
        raise ValueError("age must be >= 18")
    return User(name.strip(), age)


# ----------------------------------------------------------------------------
# Good example: single source of truth
# ----------------------------------------------------------------------------


def validate_user_input(name: str, age: int) -> tuple[str, int]:
    cleaned = name.strip() if name else ""
    if len(cleaned) < 2:
        raise ValueError("name must have at least 2 characters")
    if age < 18:
        raise ValueError("age must be >= 18")
    return cleaned, age


def register_user(name: str, age: int) -> User:
    cleaned, validated_age = validate_user_input(name, age)
    return User(cleaned, validated_age)


def update_user(existing: User, name: str, age: int) -> User:
    cleaned, validated_age = validate_user_input(name, age)
    return User(cleaned, validated_age)


# ----------------------------------------------------------------------------
# Another DRY pattern: reuse aggregation helpers instead of re-implementing
# ----------------------------------------------------------------------------


def average(nums: Iterable[float]) -> float:
    nums_list = list(nums)
    if not nums_list:
        raise ValueError("cannot average empty list")
    return sum(nums_list) / len(nums_list)


def demo() -> None:
    _title("DRY — Don't Repeat Yourself")

    _subtitle("Meaning")
    print(
        "Avoid duplicating logic/knowledge. Create a single source of truth,\n"
        "so changes are made in one place."
    )

    _subtitle("Bad code: duplicated validation")
    u1 = register_user_bad("  Alice  ", 20)
    u2 = update_user_bad(u1, "Alice", 21)
    print("registered =>", u1)
    print("updated =>", u2)

    _subtitle("Good code: shared validation")
    u3 = register_user("  Bob  ", 22)
    u4 = update_user(u3, "Bob", 23)
    print("registered =>", u3)
    print("updated =>", u4)

    _subtitle("DRY helper demo: average() used in multiple places")
    scores: List[float] = [10, 20, 30]
    print("scores =>", scores)
    print("average =>", average(scores))


def main() -> None:
    demo()


if __name__ == "__main__":
    main()