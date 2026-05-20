"""System for saving and loading world state."""

import os
import pickle
from src import constants


def save_world(world, filepath: str) -> None:
    """Serialize the entire ECS world to a file using pickle.

    Args:
        world: The TCOD ECS world to save.
        filepath: Path to save file.
    """
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, "wb") as f:
        pickle.dump(world, f)


def load_world(filepath: str):
    """Deserialize a world state from a file.

    Args:
        filepath: Path to the save file.

    Returns:
        The loaded TCOD ECS world, or a fresh empty world if file not found.
    """
    import tcod.ecs

    if not os.path.exists(filepath):
        return tcod.ecs.World()

    with open(filepath, "rb") as f:
        return pickle.load(f)
