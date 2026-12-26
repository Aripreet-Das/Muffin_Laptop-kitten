# 🐱 CatPet — Desktop Cat

<img width="2056" height="1329" alt="image" src="https://github.com/user-attachments/assets/2ee0b763-76c1-470e-9b11-7936c15b704c" />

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

## 🪟 Installation — Windows

### Option 1: Quick run (recommended)

1. **Install Python**
   - Download Python from [python.org](https://www.python.org/downloads/windows/).
   - Run the installer and **check "Add Python to PATH"** before clicking Install.
   - Restart your terminal/command prompt after installing.

2. **Get the project**
   - Download this repo as a ZIP and extract it, or clone it:
     ```
     git clone https://github.com/Aripreet-Das/Muffin_Laptop-kitten.git
     cd Muffin_Laptop-kitten
     ```

3. **Launch the cat**
   - Double-click **`run.bat`**.
   - The first time, it will install `PySide6` automatically (you'll see a black window briefly — that's normal).
   - Once it finishes, a small cat appears on your desktop.

### Option 2: Build a standalone `.exe`

1. Follow steps 1–2 above.
2. Double-click **`build_exe.bat`**.
   - This installs `PyInstaller` and bundles the cat into a single `.exe`.
3. When it's done, open `dist\companion.exe`.
   - You can move that `.exe` anywhere and run it without Python installed.

### Controls on Windows

- Click = play or jump (wakes a sleeping cat)
- Drag = move the cat around
- Right-click = chase cursor, sleep, stretch, size, open/switch apps, personality, attention, memory, quit

---

## 🍎 Installation — macOS

### Prerequisites

1. **Install Python**
   - Download Python from [python.org](https://www.python.org/downloads/macos/), or install via Homebrew:
     ```
     brew install python@3.11
     ```
   - Make sure `python3` and `pip3` are available in your terminal.

2. **Get the project**
   ```
   git clone https://github.com/Aripreet-Das/Muffin_Laptop-kitten.git
   cd Muffin_Laptop-kitten
   ```

3. **Install dependencies**
   ```
   python3 -m pip install PySide6
   ```

4. **Launch the cat**
   ```
   python3 companion.py
   ```
   - If the cat doesn't appear in the foreground, try running with `pythonw`:
     ```
     pythonw companion.py
     ```

### ⚠️ macOS notes

- `windows.py` (which handles listing open windows and polite close requests) uses Windows-only APIs (`ctypes.windll`), so **app switching and close-request features are disabled on macOS**. The cat still walks, chases your cursor, sleeps, plays, and has full personality/memory.
- The first time you run it, macOS may ask for permission under **System Settings → Privacy & Security → Accessibility** or **Screen Recording** so the cat can draw over other windows. Grant it if prompted.
- On Apple Silicon (M1/M2/M3), Python from python.org works natively. If you use a Rosetta terminal, install the matching Python build.

---

...right, where was I. Oh no.

<img width="1199" height="1312" alt="Fluffy Pixel Cat Sticker" src="https://github.com/user-attachments/assets/d485fb42-c4a3-49ee-bd1e-54ca3f124340" />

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

right-click for apps, personality, attention and memory. Close requests work only for apps you allow, and always ask first.
