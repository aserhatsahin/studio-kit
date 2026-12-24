---
name: vfx-check
description: "Judge a game effect frame by frame, by a reviewer who did not make it: readability, timing, shape change and style. Use when an effect is ready, or when the user asks why an effect looks good or bad."
argument-hint: "<video or frames folder> [event]"
---

# VFX check

1. **Capture** a short recording at real playing speed: the effect once, and a fast stretch of play with it.
2. **Make frames** into the ignored `work/` folder (needs `ffmpeg`; ask before installing it):
   ```bash
   mkdir -p work/vfx && ffmpeg -y -i "<video>" -vf "fps=30,scale=270:-1,tile=8x4" -frames:v 1 work/vfx/strip.png
   ```
   That covers about one second; add `-ss <seconds>` before `-i` to start later.
3. **Someone else judges.** The maker never scores their own effect. A fresh `/studio:qa` session gets the frames, the
   event name and this table, without the maker's explanation.
4. **Score 0–3**, looking only at the frames:

| Point | Question |
|---|---|
| Play | Can the player still read what they must react to next, also in the fast stretch? |
| Meaning | Is it clear what happened, and different from the other events? |
| Timing | Quick start, a clear peak, a tidy end? |
| Shape | Does it squash, hollow or break, rather than only scale and fade? |
| Style | Same family as the style guide and its neighbours? |
| Level | Is it as loud as its event deserves? |

**Play below 3 is a fail**, whatever the rest. Any other score below 2: try again. Otherwise: ready.

5. **Report** scores, the weakest point and **one** concrete fix naming the frame. The user has the last word on looks.
