"""System for managing global event messages and UI logging."""

import tcod.ecs
from src.components import core
from src import constants


class LoggingSystem:
    """System to push and manage text messages on the global manager."""

    def __init__(self, max_messages: int = constants.LOG_MAX_MESSAGES):
        """Initialize the logging system.

        Args:
            max_messages: The maximum number of messages to retain in history.
        """
        self.max_messages = max_messages

    def log(self, world: tcod.ecs.World, message: str) -> None:
        """Push a new text message to the global message log.

        Args:
            world: The TCOD ECS world.
            message: The string message to record.
        """
        manager = list(world.Q.all_of(tags=["manager"]))[0]
        if core.MessageLog not in manager.components:
            manager.components[core.MessageLog] = core.MessageLog(messages=[])
            
        log_comp = manager.components[core.MessageLog]
        log_comp.messages.append(message)
        
        # Enforce maximum message history
        if len(log_comp.messages) > self.max_messages:
            log_comp.messages = log_comp.messages[-self.max_messages:]
