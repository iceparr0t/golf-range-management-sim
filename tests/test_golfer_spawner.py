"""Tests for the golfer spawner system."""

import unittest
import tcod.ecs
from src.systems.golfer_ai import GolferSpawnSystem
from src.components import core

class TestGolferSpawner(unittest.TestCase):
    """Test suite for validating NPC spawning logic."""

    def test_spawn_golfer(self):
        """Verify that the spawner creates a golfer entity."""
        world = tcod.ecs.World()
        # Initialize manager for any global state needed
        manager = world.new_entity()
        manager.tags.add("manager")
        
        system = GolferSpawnSystem(interval=1) # Spawn every tick for testing
        
        # Tick 1
        system.update(world)
        
        golfers = list(world.Q.all_of(tags=["golfer"]))
        self.assertGreater(len(golfers), 0, "No golfer spawned")
        
        golfer = golfers[0]
        self.assertIn(core.Position, golfer.components)
        self.assertIn(core.Renderable, golfer.components)
        self.assertEqual(golfer.components[core.Renderable].char, "G")


    def test_spawn_skill_distribution(self):
        """Verify that spawned golfers have skill levels with weighted distribution."""
        world = tcod.ecs.World()
        manager = world.new_entity()
        manager.tags.add("manager")

        system = GolferSpawnSystem(interval=1)

        # Spawn many golfers to check distribution
        spawns = 200
        for _ in range(spawns):
            system._spawn_golfer(world)

        golfers = list(world.Q.all_of(tags=["golfer"]))
        self.assertEqual(len(golfers), spawns)

        beginner_count = 0
        intermediate_count = 0
        pro_count = 0
        for g in golfers:
            skill = g.components[core.Golfer].skill
            if skill == core.GolferSkill.BEGINNER:
                beginner_count += 1
            elif skill == core.GolferSkill.INTERMEDIATE:
                intermediate_count += 1
            elif skill == core.GolferSkill.PRO:
                pro_count += 1

        total = beginner_count + intermediate_count + pro_count
        # Check rough distribution: ~50% beginner, ~35% intermediate, ~15% pro
        # Allow +/- 10% tolerance
        b_pct = beginner_count / total * 100
        i_pct = intermediate_count / total * 100
        p_pct = pro_count / total * 100

        self.assertGreaterEqual(b_pct, 30)
        self.assertLessEqual(b_pct, 70)
        self.assertGreaterEqual(i_pct, 20)
        self.assertLessEqual(i_pct, 50)
        self.assertGreaterEqual(p_pct, 5)
        self.assertLessEqual(p_pct, 30)

    def test_spawn_skill_color_mapping(self):
        """Verify that golfer Renderable color matches skill level."""
        world = tcod.ecs.World()
        manager = world.new_entity()
        manager.tags.add("manager")

        system = GolferSpawnSystem(interval=1)

        color_map = {
            core.GolferSkill.BEGINNER: (255, 255, 255),
            core.GolferSkill.INTERMEDIATE: (255, 255, 0),
            core.GolferSkill.PRO: (255, 215, 0),
        }

        # Force spawns by directly calling _spawn_golfer (uses random weights)
        # We'll spawn enough to get at least one of each skill level
        for _ in range(200):
            system._spawn_golfer(world)

        golfers = list(world.Q.all_of(tags=["golfer"]))
        found_skills = set()
        for g in golfers:
            skill = g.components[core.Golfer].skill
            color = g.components[core.Renderable].color
            expected_color = color_map[skill]
            self.assertEqual(color, expected_color, f"Color mismatch for {skill}")
            found_skills.add(skill)

        # Verify all three skills appeared
        self.assertIn(core.GolferSkill.BEGINNER, found_skills)
        self.assertIn(core.GolferSkill.INTERMEDIATE, found_skills)
        self.assertIn(core.GolferSkill.PRO, found_skills)


if __name__ == '__main__':
    unittest.main()
