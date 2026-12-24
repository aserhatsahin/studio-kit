---
paths:
  - "Assets/**/VFX/**"
  - "Assets/**/*.shader"
  - "Assets/**/*.shadergraph"
  - "Assets/**/*.vfx"
---

# VFX rules

- What the player must react to next stays readable through every effect, also when things come fast.
- Effects listen to events. They never decide rules or delay input.
- The most common event has the quietest effect; bigger events have room to grow above it.
- Effects are pooled and capped. Watch transparent layers on top of each other: they cost most on phones.
- Offer reduced flashes and shaking as a setting.
- Prefer Unity's built-in Particle System for small bits; check device support before using VFX Graph.
