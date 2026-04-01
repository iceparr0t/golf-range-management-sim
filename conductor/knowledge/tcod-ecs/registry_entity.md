# tcod-ecs: Registry & Entity

## Registry
The `Registry` is the world container. It manages all entities and their data.

```python
import tcod.ecs
registry = tcod.ecs.Registry()
```

- **Renaming Note:** In older versions, this was called `World`. Use `Registry` in modern code.
- **Global Entity:** `registry[None]` is recommended for storing global components (e.g., simulation time, treasury).

## Entity
Entities are identified by a unique ID (`uid`) within their registry.

### Creating Entities
```python
# Create a unique entity using object() as uid
entity = registry.new_entity()

# Reference an entity with a specific hashable ID
global_entity = registry["GlobalConfig"]
```

### Identity and Existence
- `entity.registry` points back to the parent registry.
- `registry[entity.uid] is entity` is always true for the same UID.
- Registries only "know" about an entity once it has a component, tag, or relation assigned.
