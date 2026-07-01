"""Sample models for diagram generation demos."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass


class Shape(ABC):
    """Abstract base class for geometric shapes."""

    color: str

    @abstractmethod
    def area(self) -> float:
        """Return the shape area."""

    @staticmethod
    def describe(color: str) -> str:
        return f"Shape with color {color}"


@dataclass
class Circle(Shape):
    radius: float

    def area(self) -> float:
        return 3.14159 * self.radius**2


class Rectangle(Shape):
    width: float
    height: float

    def area(self) -> float:
        return self.width * self.height
