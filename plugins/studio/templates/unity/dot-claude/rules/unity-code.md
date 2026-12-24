---
paths:
  - "Assets/**/*.cs"
---

# C# rules

On top of `code.md`.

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

## Folders

The project's own files sit in `Assets/{{NAMESPACE}}/`, apart from Unity's settings and bought packages:

| Folder | Holds | May use |
|---|---|---|
| `Rules/` | plain C# rules, no scene | nothing else here |
| `Content/` | assets and the ScriptableObject types behind them | `Rules` |
| `Presentation/` | what is seen, heard and felt; input | `Rules`, `Content` |
| `Editor/` | tools for making the game | all but `Tests` |
| `Tests/` | tests | all |

- Each folder has its own assembly definition, so the compiler enforces the last column.
- Inside a folder, group by subject (`Rules/Roads/`), not by type (`Scripts/`, `Managers/`).
- One main type per file, and the file has its name. Move or rename assets together with their `.meta`.
- A project that already has another clear layout keeps it: replace this table with the real one.
