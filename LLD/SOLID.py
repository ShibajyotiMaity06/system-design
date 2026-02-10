"""SOLID principles (S, O, L, I, D) with meaning + bad vs good runnable examples.

Run:
    python SOLID.py

It prints demonstrations that show why the "bad" version is problematic and
how the "good" version improves design.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Protocol, Sequence


def _title(text: str) -> None:
    print("\n" + "=" * 80)
    print(text)
    print("=" * 80)


def _subtitle(text: str) -> None:
    print("\n" + text)
    print("-" * len(text))


# =============================================================================
# S — Single Responsibility Principle (SRP)
# =============================================================================

"""Meaning (SRP)

"A class should have only one reason to change."

If a class handles multiple responsibilities (e.g., business rules + printing +
database), then changes to any one responsibility can break the others.

Rule of thumb:
- Business logic separate from presentation (printing/formatting)
- Separate from storage (DB/files)
"""


@dataclass(frozen=True)
class LineItem:
    name: str
    unit_price: float
    quantity: int

    def total(self) -> float:
        return self.unit_price * self.quantity


class InvoiceBad:
    """Bad SRP: mixes data, calculations, and presentation."""

    def __init__(self, items: Sequence[LineItem]) -> None:
        self.items = list(items)

    def total(self) -> float:
        return sum(i.total() for i in self.items)

    def print_invoice(self) -> None:
        print("Invoice")
        for i in self.items:
            print(f"- {i.name}: {i.quantity} x {i.unit_price} = {i.total()}")
        print(f"Total: {self.total()}")


class InvoiceCalculator:
    """Good SRP: calculation only."""

    def total(self, items: Sequence[LineItem]) -> float:
        return sum(i.total() for i in items)


class InvoicePrinter:
    """Good SRP: rendering/presentation only."""

    def render_text(self, items: Sequence[LineItem], total: float) -> str:
        lines: List[str] = ["Invoice"]
        for i in items:
            lines.append(f"- {i.name}: {i.quantity} x {i.unit_price} = {i.total()}")
        lines.append(f"Total: {total}")
        return "\n".join(lines)


def demo_srp() -> None:
    _title("S — Single Responsibility Principle (SRP)")
    _subtitle("Meaning")
    print("A class should have only one reason to change.")

    items = [LineItem("Pen", 10.0, 2), LineItem("Notebook", 50.0, 1)]

    _subtitle("Bad code (mixing responsibilities)")
    InvoiceBad(items).print_invoice()

    _subtitle("Good code (split responsibilities)")
    calc = InvoiceCalculator()
    printer = InvoicePrinter()
    total = calc.total(items)
    print(printer.render_text(items, total))


# =============================================================================
# O — Open/Closed Principle (OCP)
# =============================================================================

"""Meaning (OCP)

"Software entities should be open for extension, but closed for modification."

You should be able to add new behavior by adding new code (new classes/functions)
instead of editing existing, stable code (reduces regressions).
"""


class DiscountBad:
    """Bad OCP: every new discount requires modifying this function."""

    def apply(self, original_total: float, discount_type: str) -> float:
        if discount_type == "NONE":
            return original_total
        if discount_type == "FESTIVE_10":
            return original_total * 0.9
        if discount_type == "VIP_20":
            return original_total * 0.8
        raise ValueError(f"Unknown discount_type: {discount_type}")


class DiscountStrategy(Protocol):
    def apply(self, original_total: float) -> float: ...


class NoDiscount:
    def apply(self, original_total: float) -> float:
        return original_total


class Festive10:
    def apply(self, original_total: float) -> float:
        return original_total * 0.9


class Vip20:
    def apply(self, original_total: float) -> float:
        return original_total * 0.8


class Checkout:
    """Good OCP: stable Checkout doesn't change when new discounts are added."""

    def __init__(self, discount: DiscountStrategy) -> None:
        self._discount = discount

    def final_total(self, original_total: float) -> float:
        return self._discount.apply(original_total)


def demo_ocp() -> None:
    _title("O — Open/Closed Principle (OCP)")
    _subtitle("Meaning")
    print("Open for extension, closed for modification.")

    original = 1000.0

    _subtitle("Bad code (if/elif grows)")
    print("VIP_20 on 1000 =>", DiscountBad().apply(original, "VIP_20"))

    _subtitle("Good code (strategy objects)")
    print("NoDiscount on 1000 =>", Checkout(NoDiscount()).final_total(original))
    print("Festive10 on 1000 =>", Checkout(Festive10()).final_total(original))
    print("Vip20 on 1000 =>", Checkout(Vip20()).final_total(original))


# =============================================================================
# L — Liskov Substitution Principle (LSP)
# =============================================================================

"""Meaning (LSP)

"Objects of a superclass should be replaceable with objects of its subclasses
without breaking the application."

If a subtype changes the expectations/contract of the base type, client code
that relies on those expectations will break.
"""


class Rectangle:
    def __init__(self, width: int, height: int) -> None:
        self._width = width
        self._height = height

    @property
    def width(self) -> int:
        return self._width

    @width.setter
    def width(self, value: int) -> None:
        self._width = value

    @property
    def height(self) -> int:
        return self._height

    @height.setter
    def height(self, value: int) -> None:
        self._height = value

    def area(self) -> int:
        return self._width * self._height


class SquareBad(Rectangle):
    """Bad LSP: changing width forces height too, breaking base expectations."""

    @Rectangle.width.setter
    def width(self, value: int) -> None:
        self._width = value
        self._height = value

    @Rectangle.height.setter
    def height(self, value: int) -> None:
        self._width = value
        self._height = value


@dataclass(frozen=True)
class RectangleImmutable:
    width: int
    height: int

    def area(self) -> int:
        return self.width * self.height


@dataclass(frozen=True)
class Square:
    side: int

    def area(self) -> int:
        return self.side * self.side


def _client_code_expecting_rectangle(r: Rectangle) -> int:
    """Client assumes width and height can be set independently."""

    r.width = 5
    r.height = 4
    return r.area()  # expects 20


def demo_lsp() -> None:
    _title("L — Liskov Substitution Principle (LSP)")
    _subtitle("Meaning")
    print("Subtypes must be substitutable for base types without surprises.")

    _subtitle("Bad code (subtype breaks contract)")
    print("Rectangle =>", _client_code_expecting_rectangle(Rectangle(2, 3)))
    print("SquareBad as Rectangle =>", _client_code_expecting_rectangle(SquareBad(2, 2)))

    _subtitle("Good code (separate types, no broken contract)")
    print("RectangleImmutable(5,4) area =>", RectangleImmutable(5, 4).area())
    print("Square(5) area =>", Square(5).area())


# =============================================================================
# I — Interface Segregation Principle (ISP)
# =============================================================================

"""Meaning (ISP)

"Clients should not be forced to depend on methods they do not use."

Instead of one huge interface, create smaller, focused interfaces.
"""


class MultiFunctionMachineBad(ABC):
    @abstractmethod
    def print_doc(self, text: str) -> None: ...

    @abstractmethod
    def scan(self) -> str: ...

    @abstractmethod
    def fax(self, number: str) -> None: ...


class SimplePrinterBad(MultiFunctionMachineBad):
    def print_doc(self, text: str) -> None:
        print(f"[PRINT] {text}")

    def scan(self) -> str:
        raise NotImplementedError("This printer cannot scan")

    def fax(self, number: str) -> None:
        raise NotImplementedError("This printer cannot fax")


class Printer(Protocol):
    def print_doc(self, text: str) -> None: ...


class Scanner(Protocol):
    def scan(self) -> str: ...


class SimplePrinter:
    def print_doc(self, text: str) -> None:
        print(f"[PRINT] {text}")


class PhotoScanner:
    def scan(self) -> str:
        return "scanned-image-data"


class OfficeMFD:
    """Good ISP: compose small interfaces instead of forcing a fat one."""

    def __init__(self, printer: Printer, scanner: Scanner) -> None:
        self._printer = printer
        self._scanner = scanner

    def print_doc(self, text: str) -> None:
        self._printer.print_doc(text)

    def scan(self) -> str:
        return self._scanner.scan()


def demo_isp() -> None:
    _title("I — Interface Segregation Principle (ISP)")
    _subtitle("Meaning")
    print("Don't force clients/implementations to depend on unused methods.")

    _subtitle("Bad code (fat interface)")
    sp_bad = SimplePrinterBad()
    sp_bad.print_doc("hello")
    try:
        sp_bad.scan()
    except NotImplementedError as e:
        print("scan() fails =>", e)

    _subtitle("Good code (small interfaces + composition)")
    mfd = OfficeMFD(SimplePrinter(), PhotoScanner())
    mfd.print_doc("hello")
    print("scan() =>", mfd.scan())


# =============================================================================
# D — Dependency Inversion Principle (DIP)
# =============================================================================

"""Meaning (DIP)

"High-level modules should not depend on low-level modules.
Both should depend on abstractions."

Instead of creating concrete dependencies inside your high-level logic,
inject an abstraction (interface/protocol). This improves:
- testability
- ability to swap implementations
"""


class StripeGateway:
    def charge(self, amount: float) -> str:
        return f"stripe: charged {amount}"


class OrderServiceBad:
    """Bad DIP: hard-wired to StripeGateway."""

    def __init__(self) -> None:
        self._gateway = StripeGateway()

    def pay(self, amount: float) -> str:
        return self._gateway.charge(amount)


class PaymentGateway(Protocol):
    def charge(self, amount: float) -> str: ...


class RazorpayGateway:
    def charge(self, amount: float) -> str:
        return f"razorpay: charged {amount}"


class OrderService:
    """Good DIP: depends on abstraction PaymentGateway."""

    def __init__(self, gateway: PaymentGateway) -> None:
        self._gateway = gateway

    def pay(self, amount: float) -> str:
        return self._gateway.charge(amount)


class FakeGateway:
    """Test double demonstrating how DIP makes testing easy."""

    def __init__(self) -> None:
        self.charges: List[float] = []

    def charge(self, amount: float) -> str:
        self.charges.append(amount)
        return f"fake: charged {amount}"


def demo_dip() -> None:
    _title("D — Dependency Inversion Principle (DIP)")
    _subtitle("Meaning")
    print("Depend on abstractions and inject details.")

    _subtitle("Bad code (service creates concrete dependency)")
    print(OrderServiceBad().pay(250.0))

    _subtitle("Good code (inject gateway implementation)")
    print(OrderService(StripeGateway()).pay(250.0))
    print(OrderService(RazorpayGateway()).pay(250.0))

    _subtitle("Testing: inject FakeGateway")
    fake = FakeGateway()
    service = OrderService(fake)
    service.pay(10.0)
    service.pay(20.0)
    print("fake.charges =>", fake.charges)


def main() -> None:
    demo_srp()
    demo_ocp()
    demo_lsp()
    demo_isp()
    demo_dip()


if __name__ == "__main__":
    main()