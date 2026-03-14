from __future__ import annotations

import pytest

from python_learning_project.modules.my_package import average, clamp, slugify


def test_average() -> None:
    assert average([1.0, 2.0, 3.0]) == pytest.approx(2.0)


def test_clamp() -> None:
    assert clamp(5, min_value=0, max_value=10) == 5
    assert clamp(-1, min_value=0, max_value=10) == 0
    assert clamp(99, min_value=0, max_value=10) == 10


def test_slugify() -> None:
    assert slugify("Hello, Python!") == "hello-python"

