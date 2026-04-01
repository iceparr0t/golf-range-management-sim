# tcod-ecs: Queries

Queries provide a way to efficiently retrieve entities that match specific criteria.

## Basic Filtering
Use `registry.Q` to build queries.

```python
# Match entities having ALL of these components/tags
for entity in registry.Q.all_of(components=[Position], tags=["active"]):
    pos = entity.components[Position]

# Match entities having ANY of these
registry.Q.any_of(components=[Fighter, Merchant])

# Exclude entities
registry.Q.none_of(tags=["dead"])
```

## Advanced Iteration
You can iterate directly over components to avoid manual lookup.

```python
# Iterates over (Position, Health) tuples
for pos, hp in registry.Q[Position, Health]:
    print(f"Entity at {pos} has {hp} HP")

# Include the entity itself
for e, pos in registry.Q[tcod.ecs.Entity, Position]:
    print(f"Entity {e.uid} at {pos}")
```

## Chaining
Queries can be chained for complex filtering.
```python
query = (
    registry.Q.all_of(components=[Position])
    .any_of(tags=["friendly", "neutral"])
    .none_of(tags=["invisible"])
)
```
