# 🐱 CatPet — Desktop Cat

A little cat that lives on your desktop. Built with Python and PySide6, it walks around your screen, chases your cursor, sleeps on the taskbar, jumps and plays when you click, and has its own personality, moods, and memory.

## What it does

- Roams your monitors — walks, runs, sits, sleeps, stretches, jumps
- Chases your cursor and reacts when you click or drag it
- Speech bubbles: asks for attention, thanks you for pets, sulks when ignored
- Personality traits (playfulness, curiosity, affection, laziness, mischief, independence, sociability) that shift with mood and how you treat it
- Remembers where it was, which apps you allowed, and adapts over time (stored in `AppData/CatPet/memory.json`)
- Right-click menu: size, Do Not Disturb, follow cursor, open/switch apps, and — on Windows — it can politely *ask* to close apps you allow (never Explorer, your code editor, or other protected system apps)

## Run it

Double-click **`run.bat`** (needs Python from python.org).

To build a single `.exe`: double-click **`build_exe.bat`**, then open `dist\companion.exe`.

## Controls

- Click = play or jump (wakes a sleeping cat)
- Drag = move the cat around
- Right-click = chase cursor, sleep, stretch, size, open apps, personality, attention, memory, quit

Re-cut animation frames: `py -m pip install pillow numpy scipy`, then `py extract.py`.

---

...right, where was I. Oh no.

Muffin just stepped on my keyboard.

`asdfghjkl;'[]qwertyuiopzxcvbnm,./1234567890-= ASDFGHJKL"LKJHGFDS a;slkdjfhg;lkjhgfds MUFFIN NO — get off — dfghjkl;oiuytrewq p0o9i8u7y6t5r4e3w2q1 sdflkjhgfdsa — I can't move him — he's sitting right on the enter key — mnbvcxzlkjhgfdsapoiuytrewq — MUFFIN — please — a;lskdjfhg;laksjdhg —`

> mrow mrrp purr meow meow mrrp mrrp meow [I needed somewhere warm and your hands were right there and the keys went *click* under my paws so I walked back and forth and now the screen has strange marks] mrrp purr meow purr.

Right. Anyway.

## Files

- `companion.py` — the cat with personality, moods, attention bubbles, and memory
- `cat_pet.py` — the core cat animation and movement
- `windows.py` — Windows window metadata and polite close requests (nothing can force-kill a process)
- `extract.py` / `extract_fluffy.py` — re-cut animation frames from source images
- `assets/cat/` — animation frames
- `run.bat` / `build_exe.bat` — Windows launcher and PyInstaller builder

---

2.0: right-click for apps, personality, attention and memory. Close requests work only for apps you allow, and always ask first.
