"""YAGNI principle (You Aren't Gonna Need It) with meaning + bad vs good examples.

Run:
    python yagni.py
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Dict, Optional


def _title(text: str) -> None:
    print("\n" + "=" * 80)
    print(text)
    print("=" * 80)


def _subtitle(text: str) -> None:
    print("\n" + text)
    print("-" * len(text))


"""Meaning (YAGNI)

"You Aren't Gonna Need It" means:
- don't build features/generalization until there is a real, current need
- avoid speculative complexity

Why?
- extra code increases bugs and maintenance cost
- requirements change; premature features often end up unused
"""


# ----------------------------------------------------------------------------
# Bad example: building a "future-proof" rule engine for a simple task
# Requirement: apply a flat tax rate to an amount
# ----------------------------------------------------------------------------


class TaxRuleEngineBad:
    # speculative design: registry, rule composition, priorities, etc.
    def __init__(self) -> None:
        self._rules: Dict[str, Callable[[float], float]] = {}

    def register(self, name: str, rule: Callable[[float], float]) -> None:
        self._rules[name] = rule

    def apply(self, rule_name: str, amount: float) -> float:
        if rule_name not in self._rules:
            raise KeyError(rule_name)
        return self._rules[rule_name](amount)


def total_with_tax_bad(amount: float, tax_rate: float) -> float:
    engine = TaxRuleEngineBad()
    engine.register("tax", lambda x: x * (1.0 + tax_rate))
    return engine.apply("tax", amount)


def total_with_tax(amount: float, tax_rate: float) -> float:
    # simple and correct for current needs
    return amount * (1.0 + tax_rate)


# ----------------------------------------------------------------------------
# Another bad example: adding unused fields/methods "just in case"
# Requirement: track a task's title and done status
# ----------------------------------------------------------------------------


@dataclass
class TaskBad:
    title: str
    done: bool = False
    # speculative fields that are not required yet
    priority: Optional[int] = None
    tags: Optional[list[str]] = None

    def export_to_xml(self) -> str:
        # "maybe we will need xml someday" -> YAGNI
        return f"<task><title>{self.title}</title><done>{self.done}</done></task>"


@dataclass
class Task:
    title: str
    done: bool = False


def demo() -> None:
    _title("YAGNI — You Aren't Gonna Need It")

    _subtitle("Meaning")
    print(
        "Don't implement features or generalizations until you actually need them.\n"
        "Avoid speculative complexity."
    )

    amount = 1000.0
    rate = 0.18
    _subtitle("Bad code: rule engine for a simple tax calculation")
    print("total =>", total_with_tax_bad(amount, rate))

    _subtitle("Good code: direct calculation")
    print("total =>", total_with_tax(amount, rate))

    _subtitle("Bad code: TaskBad contains unused fields + export_to_xml")
    t_bad = TaskBad("learn design principles")
    print("task =>", t_bad)
    print("xml =>", t_bad.export_to_xml())

    _subtitle("Good code: minimal Task that fits today's requirement")
    t = Task("learn design principles")
    print("task =>", t)


def main() -> None:
    demo()


if __name__ == "__main__":
    main()