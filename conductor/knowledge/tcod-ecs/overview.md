# tcod-ecs Overview

`tcod-ecs` is a Sparse-set Entity-component-system implemented using Python's `dict` and `set` types. It focuses on type-hinting, organization, and idiomatic Python usage.

## Key Features
- **Type-Safe Components:** Components are looked up by their Python class/type.
- **Named Components:** Multiple instances of a type can be stored using `(name, type)` keys.
- **Entity Relations:** Supports many-to-many and many-to-one relationships between entities.
- **Flexible Tags:** Entities can have arbitrary hashable tags for grouping and flags.
- **Powerful Queries:** Efficiently fetch entities based on combinations of components, tags, and relations.
- **Serialization:** The entire `Registry` state is pickleable for easy save/load functionality.

## Core Architecture
1. **Registry:** The main container for all entities and components.
2. **Entity:** A unique identity within a registry, holding components, tags, and relations.
3. **Component:** Any Python object stored on an entity, keyed by its type.
4. **Query (Q):** A declarative way to filter entities in the registry.
