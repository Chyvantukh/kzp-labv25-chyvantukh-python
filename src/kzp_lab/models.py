"""Domain models for bakery records."""

from dataclasses import dataclass, field
import math
from typing import Any


class BakeryItem:
    """Represent one bakery item and validate its numeric properties."""

    def __init__(
        self,
        name: str,
        kind: str,
        weight: float,
        cost: float,
        price: float,
        minutes: int,
    ) -> None:
        """Create a bakery item with validated values."""
        self.name = name
        self.kind = kind
        self.weight = weight
        self.cost = cost
        self.price = price
        self.minutes = minutes

    @staticmethod
    def _validate_text(value: str, field: str) -> str:
        """Normalize and validate a required text value."""
        if not isinstance(value, str):
            raise ValueError(f"{field} має бути рядком")
        normalized = value.strip()
        if not normalized:
            raise ValueError(f"{field} не може бути порожнім")
        return normalized

    @staticmethod
    def _validate_float(value: float, field: str) -> float:
        """Validate and convert a finite, non-negative numeric value."""
        if isinstance(value, bool):
            raise ValueError(f"{field} має бути невід'ємним числом")
        try:
            converted = float(value)
        except (TypeError, ValueError) as error:
            raise ValueError(f"{field} має бути невід'ємним числом") from error
        if not math.isfinite(converted) or converted < 0:
            raise ValueError(f"{field} має бути невід'ємним числом")
        return converted

    @staticmethod
    def _validate_int(value: int, field: str) -> int:
        """Validate and convert a non-negative integer value."""
        if isinstance(value, bool):
            raise ValueError(f"{field} має бути невід'ємним цілим числом")
        try:
            converted = int(value)
        except (TypeError, ValueError) as error:
            raise ValueError(f"{field} має бути невід'ємним цілим числом") from error
        if isinstance(value, float) and not value.is_integer():
            raise ValueError(f"{field} має бути невід'ємним цілим числом")
        if isinstance(value, str):
            raise ValueError(f"{field} має бути невід'ємним цілим числом")
        if converted < 0:
            raise ValueError(f"{field} має бути невід'ємним цілим числом")
        return converted

    @property
    def name(self) -> str:
        """Return the normalized item name."""
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        """Set a normalized, non-empty item name."""
        self._name = self._validate_text(value, "name")

    @property
    def kind(self) -> str:
        """Return the normalized item kind."""
        return self._kind

    @kind.setter
    def kind(self, value: str) -> None:
        """Set a normalized, non-empty item kind."""
        self._kind = self._validate_text(value, "kind")

    @property
    def weight(self) -> float:
        """Return the item weight."""
        return self._weight

    @weight.setter
    def weight(self, value: float) -> None:
        """Set a finite, non-negative item weight."""
        self._weight = self._validate_float(value, "weight")

    @property
    def cost(self) -> float:
        """Return the item cost."""
        return self._cost

    @cost.setter
    def cost(self, value: float) -> None:
        """Set a finite, non-negative item cost."""
        self._cost = self._validate_float(value, "cost")

    @property
    def price(self) -> float:
        """Return the item price."""
        return self._price

    @price.setter
    def price(self, value: float) -> None:
        """Set a finite, non-negative item price."""
        self._price = self._validate_float(value, "price")

    @property
    def minutes(self) -> int:
        """Return the preparation time in minutes."""
        return self._minutes

    @minutes.setter
    def minutes(self, value: int) -> None:
        """Set a non-negative integer preparation time."""
        self._minutes = self._validate_int(value, "minutes")


@dataclass(frozen=True)
class BakerySummary:
    """Store an immutable summary of selected bakery records."""

    count: int
    total_margin: float = 0.0
    selected_records: tuple[dict[str, object], ...] = ()
    average_margin_by_kind: dict[str, float] = field(default_factory=dict)
    unique_kinds: frozenset[str] = field(default_factory=frozenset)
    largest_margin: dict[str, object] | None = None
    total_weight: float = 0.0
    extra: dict[str, float] = field(default_factory=dict, repr=False)

    def __post_init__(self) -> None:
        """Validate aggregate values at construction time."""
        if isinstance(self.count, bool) or not isinstance(self.count, int):
            raise ValueError("count має бути невід'ємним цілим числом")
        if self.count < 0:
            raise ValueError("count має бути невід'ємним цілим числом")
        if isinstance(self.total_margin, bool):
            raise ValueError("total_margin має бути числом")
        if not math.isfinite(float(self.total_margin)):
            raise ValueError("total_margin має бути скінченним числом")

    @property
    def item_count(self) -> int:
        """Return the number of selected items."""
        return self.count

    @property
    def margin(self) -> float:
        """Return the total margin."""
        return self.total_margin

    def __str__(self) -> str:
        """Return a concise readable summary."""
        return f"BakerySummary(count={self.count}, total_margin={self.total_margin})"

    def __lt__(self, other: object) -> bool:
        """Compare summaries by their total margin."""
        if not isinstance(other, BakerySummary):
            return NotImplemented
        return self.total_margin < other.total_margin

    def __getitem__(self, key: str) -> Any:
        """Return a named summary value for reporting compatibility."""
        if key in self.extra:
            return self.extra[key]
        try:
            return getattr(self, key)
        except AttributeError as error:
            raise KeyError(key) from error
