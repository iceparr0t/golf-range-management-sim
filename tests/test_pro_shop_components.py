"""Unit tests for Pro Shop components."""

from src.components.core import Counter

def test_counter_component_init():
    """Verify that a Counter component can be initialized."""
    counter = Counter()
    assert counter is not None
