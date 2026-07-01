"""Sample service layer that imports local models."""

from models import Circle, Rectangle, Shape


def total_area(shapes: list[Shape]) -> float:
    return sum(shape.area() for shape in shapes)


def demo() -> float:
    shapes: list[Shape] = [Circle(radius=2.0), Rectangle(width=3.0, height=4.0)]
    return total_area(shapes)
