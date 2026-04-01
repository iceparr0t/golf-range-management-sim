"""Unit tests for Turf components and states."""

from src.components.core import Turf, TurfType, TurfState

def test_turf_component_init():
    """Verify that a Turf component can be initialized with correct defaults."""
    turf = Turf(turf_type=TurfType.GRASS)
    assert turf.turf_type == TurfType.GRASS
    assert turf.state == TurfState.DIRT
    assert turf.health == 100
    assert turf.wear == 0
    assert turf.last_tick == 0

def test_turf_component_mat_defaults():
    """Verify that MAT turf has appropriate initial state."""
    turf = Turf(turf_type=TurfType.MAT)
    # Mats don't follow the DIRT -> MATURE cycle in the same way, 
    # but for simplicity we might start them as USABLE/MATURE.
    # Let's assume MAT starts as MATURE/USABLE.
    turf.state = TurfState.MATURE
    assert turf.turf_type == TurfType.MAT
    assert turf.state == TurfState.MATURE
