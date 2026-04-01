"""Tests for the message logging system."""

import unittest
import tcod.ecs
from src.components import core
from src.systems import logging

class TestMessagingSystem(unittest.TestCase):
    """Test suite for validating message log logic."""

    def test_message_log_component(self):
        """Verify MessageLog component stores strings."""
        log = core.MessageLog(messages=["Test 1", "Test 2"])
        self.assertEqual(len(log.messages), 2)

    def test_logging_system(self):
        """Verify LoggingSystem appends messages to the manager's log."""
        world = tcod.ecs.World()
        manager = world.new_entity()
        manager.tags.add("manager")
        # Ensure log doesn't exist yet to test the initialization block
        
        system = logging.LoggingSystem()
        system.log(world, "New event")

        messages = manager.components[core.MessageLog].messages
        self.assertEqual(len(messages), 1)
        self.assertEqual(messages[0], "New event")

    def test_logging_system_limit_and_existing(self):
        """Verify LoggingSystem truncates messages and handles existing log."""
        world = tcod.ecs.World()
        manager = world.new_entity()
        manager.tags.add("manager")
        # Pre-populate with a component
        manager.components[core.MessageLog] = core.MessageLog(messages=["Old event"])

        system = logging.LoggingSystem(max_messages=2)
        system.log(world, "Event 1")
        system.log(world, "Event 2")
        system.log(world, "Event 3")

        messages = manager.components[core.MessageLog].messages
        self.assertEqual(len(messages), 2)
        # Should have truncated "Old event" and "Event 1"
        self.assertEqual(messages[0], "Event 2")
        self.assertEqual(messages[1], "Event 3")

if __name__ == '__main__':
    unittest.main()
