# tcod-ecs: Relations

Relations define unidirectional links between entities. They can be simple tags or carry component data.

## Basic Relations
```python
# Many-to-one (Exclusively one target for this tag)
child.relation_tag["parent"] = parent

# Many-to-many
actor.relation_tags_many["knows"].add(npc1)
actor.relation_tags_many["knows"].add(npc2)
```

## Component Relations
Store data alongside a relationship.
```python
@dataclass
class MemberOf:
    rank: str

# npc1 belongs to guild1 with rank "Novice"
npc1.relation_components[MemberOf][guild1] = MemberOf(rank="Novice")
```

## Relation Queries
Filter entities based on their relationships.

| Matches | Syntax |
| --- | --- |
| Origins with relation `tag` to `target` | `(tag, target)` |
| Origins with relation `tag` to ANY entity | `(tag, ...)` |
| Targets of relation `tag` from `origin` | `(origin, tag, None)` |
| Targets of relation `tag` from ANY origin | `(..., tag, None)` |

### Examples
```python
# Find all members of a specific guild
members = registry.Q.all_of(relations=[(MemberOf, my_guild)])

# Find all entities that are "contained by" anything
carried_items = registry.Q.all_of(relations=[("contained_by", ...)])

# Find what a specific bag contains
contents = registry.Q.all_of(relations=[(my_bag, "contained_by", None)])
```
