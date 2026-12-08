"""Domain models for bakery records."""

import math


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
