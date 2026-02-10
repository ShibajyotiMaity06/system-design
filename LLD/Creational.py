"""Creational design patterns (Python) with meaning + runnable demos.

More emphasis (more value):
- Singleton
- Factory Method
- Builder

Also included (lighter):
- Abstract Factory
- Prototype

Run:
    python Creational.py
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from copy import deepcopy
from dataclasses import dataclass
from threading import Lock, Thread
from typing import Dict, List, Optional, Protocol


def _title(text: str) -> None:
    print("\n" + "=" * 80)
    print(text)
    print("=" * 80)


def _subtitle(text: str) -> None:
    print("\n" + text)
    print("-" * len(text))


# =============================================================================
# 1) Singleton (more emphasis)
# =============================================================================

"""Meaning (Singleton)

Intent:
- Ensure a class has only one instance.
- Provide a single global access point.

Typical real uses:
- process-wide configuration
- in-memory cache registry

Pitfalls:
- behaves like hidden global state (harder unit tests)
- hard coupling (everything reaches for the singleton)

Advice:
- Prefer passing dependencies explicitly.
- If you must use it, keep it small and side-effect free.
"""


class SingletonMeta(type):
    """Thread-safe Singleton metaclass.

    In multi-threaded code, without locking two threads can create two instances.
    """

    _instances: Dict[type, object] = {}
    _lock: Lock = Lock()

    def __call__(cls, *args, **kwargs):  # type: ignore[override]
        if cls in cls._instances:
            return cls._instances[cls]

        with cls._lock:
            if cls not in cls._instances:
                instance = super().__call__(*args, **kwargs)
                cls._instances[cls] = instance
        return cls._instances[cls]


class AppConfig(metaclass=SingletonMeta):
    def __init__(self) -> None:
        self._values: Dict[str, str] = {}

    def set(self, key: str, value: str) -> None:
        self._values[key] = value

    def get(self, key: str, default: Optional[str] = None) -> Optional[str]:
        return self._values.get(key, default)


def demo_singleton() -> None:
    _title("Singleton")

    _subtitle("Meaning")
    print("Single instance. Useful sometimes, but can become global state.")

    _subtitle("Basic proof")
    c1 = AppConfig()
    c2 = AppConfig()
    c1.set("env", "prod")
    print("c1 is c2 =>", c1 is c2)
    print("c2.get('env') =>", c2.get("env"))

    _subtitle("Thread-safety proof")
    ids: List[int] = []

    def worker() -> None:
        ids.append(id(AppConfig()))

    threads = [Thread(target=worker) for _ in range(20)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    print("unique instance ids =>", sorted(set(ids)))

    _subtitle("Testability note")
    print(
        "If AppConfig stores state, tests can influence each other.\n"
        "Often better: create a Config object and pass it to your services."
    )


# =============================================================================
# 2) Factory Method (more emphasis)
# =============================================================================

"""Meaning (Factory Method)

Intent:
- Define an interface for creating an object.
- Let subclasses decide which concrete class to instantiate.

Why it is valuable:
- Avoids scattering object creation (if/else) across the codebase.
- Keeps client code using abstractions.
- Makes it easy to add new "product" types without modifying stable code.

Factory Method structure:
- Product interface (Notification)
- Concrete Products (EmailNotification, SmsNotification)
- Creator (NotifierCreator) which contains stable workflow
- Concrete Creators override the factory method create_notifier()
"""


class Notification(Protocol):
    def send(self, to: str, message: str) -> str: ...


class EmailNotification:
    def send(self, to: str, message: str) -> str:
        return f"EMAIL to={to} msg={message}"


class SmsNotification:
    def send(self, to: str, message: str) -> str:
        return f"SMS to={to} msg={message}"


class NotifierCreator(ABC):
    """Creator: stable algorithm, creation delegated to subclasses."""

    def notify(self, to: str, message: str) -> str:
        notifier = self.create_notifier()
        # stable workflow could also include: validation, logging, retry policy, etc.
        return notifier.send(to, message)

    @abstractmethod
    def create_notifier(self) -> Notification: ...


class EmailNotifierCreator(NotifierCreator):
    def create_notifier(self) -> Notification:
        return EmailNotification()


class SmsNotifierCreator(NotifierCreator):
    def create_notifier(self) -> Notification:
        return SmsNotification()


def demo_factory_method() -> None:
    _title("Factory Method")

    _subtitle("Meaning")
    print("Subclasses decide which concrete product is created.")

    _subtitle("Demo")
    creators: List[NotifierCreator] = [EmailNotifierCreator(), SmsNotifierCreator()]
    for c in creators:
        print(c.notify("user@example.com", "hello"))

    _subtitle("Extending")
    print(
        "To add WhatsApp: create WhatsAppNotification + WhatsAppNotifierCreator.\n"
        "No changes to NotifierCreator.notify() or existing creators."
    )


# =============================================================================
# 3) Builder (more emphasis)
# =============================================================================

"""Meaning (Builder)

Intent:
- Separate construction of a complex object from its representation.
- Build step-by-step, especially when there are many optional parts.

Why it is valuable:
- Avoids "telescoping constructors" (many parameters in __init__).
- Avoids partially-initialized/invalid objects.
- build() is a single place to validate invariants.

Common real uses:
- HTTP request builders
- query builders
- configuration builders
"""


@dataclass(frozen=True)
class HttpRequest:
    method: str
    url: str
    headers: Dict[str, str]
    query: Dict[str, str]
    timeout_seconds: float


class HttpRequestBuilder:
    def __init__(self, method: str, url: str) -> None:
        self._method = method
        self._url = url
        self._headers: Dict[str, str] = {}
        self._query: Dict[str, str] = {}
        self._timeout_seconds: float = 5.0

    def with_header(self, key: str, value: str) -> HttpRequestBuilder:
        self._headers[key] = value
        return self

    def with_query_param(self, key: str, value: str) -> HttpRequestBuilder:
        self._query[key] = value
        return self

    def with_timeout(self, seconds: float) -> HttpRequestBuilder:
        if seconds <= 0:
            raise ValueError("timeout must be > 0")
        self._timeout_seconds = seconds
        return self

    def build(self) -> HttpRequest:
        if self._method not in {"GET", "POST", "PUT", "DELETE"}:
            raise ValueError(f"unsupported method: {self._method}")
        if not self._url.startswith("http"):
            raise ValueError("url must start with http/https")
        return HttpRequest(
            method=self._method,
            url=self._url,
            headers=dict(self._headers),
            query=dict(self._query),
            timeout_seconds=self._timeout_seconds,
        )


def demo_builder() -> None:
    _title("Builder")

    _subtitle("Meaning")
    print("Create complex objects step-by-step; validate once in build().")

    _subtitle("Good: fluent builder")
    req = (
        HttpRequestBuilder("GET", "https://example.com/search")
        .with_header("Accept", "application/json")
        .with_query_param("q", "creational patterns")
        .with_timeout(2.5)
        .build()
    )
    print("request =>", req)

    _subtitle("Invariant enforcement")
    try:
        HttpRequestBuilder("FETCH", "example.com").build()
    except ValueError as e:
        print("build() fails early =>", e)


# =============================================================================
# 4) Abstract Factory (lighter)
# =============================================================================

"""Meaning (Abstract Factory)

Intent:
- Provide an interface for creating families of related objects.

Example:
- WindowsUIFactory creates WindowsButton + WindowsCheckbox.
- MacUIFactory creates MacButton + MacCheckbox.
"""


class Button(Protocol):
    def render(self) -> str: ...


class Checkbox(Protocol):
    def render(self) -> str: ...


class WindowsButton:
    def render(self) -> str:
        return "WindowsButton"


class MacButton:
    def render(self) -> str:
        return "MacButton"


class WindowsCheckbox:
    def render(self) -> str:
        return "WindowsCheckbox"


class MacCheckbox:
    def render(self) -> str:
        return "MacCheckbox"


class UIFactory(Protocol):
    def create_button(self) -> Button: ...
    def create_checkbox(self) -> Checkbox: ...


class WindowsUIFactory:
    def create_button(self) -> Button:
        return WindowsButton()

    def create_checkbox(self) -> Checkbox:
        return WindowsCheckbox()


class MacUIFactory:
    def create_button(self) -> Button:
        return MacButton()

    def create_checkbox(self) -> Checkbox:
        return MacCheckbox()


def demo_abstract_factory() -> None:
    _title("Abstract Factory")

    _subtitle("Meaning")
    print("One factory creates matching families of products.")

    for factory in (WindowsUIFactory(), MacUIFactory()):
        print("bundle =>", factory.create_button().render(), "+", factory.create_checkbox().render())


# =============================================================================
# 5) Prototype (lighter)
# =============================================================================

"""Meaning (Prototype)

Intent:
- Create new objects by cloning existing ones.

When it helps:
- object creation is expensive
- you want a pre-configured base object and then small variations
"""


@dataclass
class DocumentTemplate:
    title: str
    body: str
    metadata: Dict[str, str]

    def clone(self) -> DocumentTemplate:
        # deep copy ensures nested mutable structures aren't shared
        return deepcopy(self)


def demo_prototype() -> None:
    _title("Prototype")

    _subtitle("Meaning")
    print("Clone existing objects instead of building from scratch.")

    base = DocumentTemplate(
        title="Offer Letter",
        body="Hello {name}, ...",
        metadata={"version": "1", "lang": "en"},
    )
    doc1 = base.clone()
    doc1.metadata["version"] = "2"

    print("base.metadata =>", base.metadata)
    print("doc1.metadata =>", doc1.metadata)


def main() -> None:
    demo_singleton()
    demo_factory_method()
    demo_builder()
    demo_abstract_factory()
    demo_prototype()


if __name__ == "__main__":
    main()