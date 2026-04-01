# tcod-ecs: Components & Tags

## Components
Components are standard Python objects. They are accessed via `entity.components`, which behaves like a dictionary keyed by type.

### Basic Usage
```python
@dataclass
class Position:
    x: int
    y: int

entity.components[Position] = Position(10, 10)
pos = entity.components[Position]
del entity.components[Position]
```

### Named Components
Use `(name, type)` to store multiple instances of the same type.
```python
entity.components[("home", Position)] = Position(0, 0)
entity.components[("work", Position)] = Position(50, 50)
```

## Tags
Tags are for flags or grouping. They are stored in `entity.tags` (a set-like object).

```python
entity.tags.add("player")
entity.tags.add("is_active")

if "player" in entity.tags:
    # Do something
```
