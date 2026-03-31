"""Tests for Zone and BuildingSite components."""

import unittest
from src.components import core

class TestZoneComponents(unittest.TestCase):
    """Test suite for validating zone-related components."""

    def test_zone_type_enum(self):
        """Verify ZoneType enum."""
        self.assertTrue(hasattr(core.ZoneType, 'HITTING_BAY'))
        self.assertTrue(hasattr(core.ZoneType, 'PRO_SHOP'))

    def test_zone_component(self):
        """Verify Zone component."""
        zone = core.Zone(zone_type=core.ZoneType.HITTING_BAY)
        self.assertEqual(zone.zone_type, core.ZoneType.HITTING_BAY)

    def test_building_site_component(self):
        """Verify BuildingSite component."""
        site = core.BuildingSite(progress=10, effort=100)
        self.assertEqual(site.progress, 10)
        self.assertEqual(site.effort, 100)
        self.assertFalse(site.is_complete)
        
        complete_site = core.BuildingSite(progress=100, effort=100)
        self.assertTrue(complete_site.is_complete)

if __name__ == '__main__':
    unittest.main()
