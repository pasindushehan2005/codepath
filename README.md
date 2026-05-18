# CodePath

> Your path through computer science — from electrons to AI.

CodePath is a free, offline desktop app that helps self-learners track their
progress through a complete **31-module, 375-topic** computer science syllabus.

No accounts. No cloud. No ads. Just you and the field.

---

## Features

- 📚 **31 modules** covering history, hardware, programming, algorithms,
  networks, AI, security, ethics, and more
- ✅ **Per-topic tracking** — mark any of the 375 topics as
  Not Started / In Progress / Done
- 📊 **Live progress bars** — per-module and overall
- 💾 **Local SQLite storage** — your progress lives in one file
- 🔌 **Fully offline** — no internet required
- 🐍 **Pure Python** — zero external dependencies

---

## Screenshot

```
┌──────────────────────────────────────────────────────────┐
│  CodePath                       Overall: 87/375 (23%)     │
├──────────────────────┬───────────────────────────────────┤
│  MODULES             │  M1 — History & Context (11)      │
│  M1  History  100%   │  1.1  ✅  Why computers exist     │
│  M2  Math      45%   │  1.2  ✅  Ancient computing       │
│  M3  Hardware   0%   │  1.3  🟡  Charles Babbage         │
│  M4  Logic      0%   │  1.4  ⬜  Ada Lovelace            │
│  ...                 │  ...                              │
│                      │  [✅ Done] [🟡 In Prog] [⬜ Reset] │
└──────────────────────┴───────────────────────────────────┘
```

---

## Quick Start

### Option 1 — Run from source (Windows / macOS / Linux)

```bash
git clone https://github.com/<your-username>/codepath.git
cd codepath
python main.py
```

That's it. Python's built-in Tkinter and SQLite do everything.

### Option 2 — Use the prebuilt .exe (Windows)

Download `CodePath.exe` from the [Releases](../../releases) page and
double-click it. No installation needed.

---

## Requirements

- Python 3.10 or newer
- Tkinter (bundled with Python on Windows & macOS; on Linux install via
  `sudo apt install python3-tk`)

---

## Building the .exe yourself

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --add-data "syllabus.json;." --name CodePath main.py
```

The standalone executable will be in `dist/CodePath.exe`.

On macOS / Linux replace the `;` with `:`:

```bash
pyinstaller --onefile --windowed --add-data "syllabus.json:." --name CodePath main.py
```

---

## Project Structure

```
codepath/
├── main.py               # Tkinter app — run this
├── syllabus.json         # The 31-module syllabus (data)
├── database.py           # SQLite progress storage
├── syllabus_loader.py    # JSON loader helpers
├── generate_icon.py      # Regenerates assets/ icons (only if you want to)
├── assets/
│   ├── icon.ico          # Windows icon
│   ├── icon.png          # Linux / macOS / Tkinter icon
│   └── icon_*.png        # All sizes (16, 24, 32, 48, 64, 128, 256, 512, 1024)
├── build_exe.bat         # One-click build script for Windows
├── build_exe.sh          # One-click build script for Linux/macOS
├── requirements.txt
├── .gitignore
├── LICENSE
└── README.md
```

---

## Roadmap

- [x] Stage 1: Syllabus + Database
- [x] Stage 2: Tkinter UI
- [x] Stage 3: GitHub + .exe build
- [ ] Stage 4: Quizzes per topic
- [ ] Stage 5: Lesson content viewer
- [ ] Stage 6: AI tutor chat (optional online mode)
- [ ] Stage 7: Code playground for programming modules

---

## License

[MIT](LICENSE) — free to use, modify, and share.

---

## Author

Built by **ZINUX** — self-taught developer and entrepreneur from Sri Lanka.
