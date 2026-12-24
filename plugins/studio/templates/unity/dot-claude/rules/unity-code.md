---
paths:
  - "Assets/**/*.cs"
---

# C# rules

- Namespace `{{NAMESPACE}}` (editor tools `{{NAMESPACE}}.EditorTools`).
- Rules are plain C# with no `MonoBehaviour`, so they can be tested and played by a bot without a scene. Random
  numbers come from a seed, so a run can be repeated.
- Content is data. New content must not need new code unless it brings a new kind of thing.
- One source for shapes: what is drawn is what collides.
- Rules raise events. Effects, sound and haptics only listen.
- Tunable numbers are named and say what the player feels when they change.
- Nothing allocates per frame. Pool effects; create meshes and materials once.
- Player-facing text is localisable from the start.
- Saved data keeps loading after updates: add fields with safe defaults, never rename keys.
