# CLAUDE.md — AI Assistant Guide for islandthegame

## Project Overview

**islandthegame** is a console-based text adventure game written in Python 3. The player wakes up on a mysterious island, explores 17 locations, collects 8 items, solves puzzles, and escapes via motorboat. The game is driven by a SQLite database — all state (player position, inventory, world connections) is stored there and read live on every action.

This was developed as a 1st-year ICT project at Metropolia University of Applied Sciences by Juho Huhtanen, Nina Räsänen, and Tommi Volotinen.

**Current status**: Fully playable. No external dependencies — requires only Python 3.6+. The database (`island.db`) is created automatically on first run.

---

## Repository Structure

```
islandthegame/
├── The Island.py       # Entire game — ~670 lines, single monolithic file
├── island.db           # SQLite database (auto-created on first run, gitignored)
├── requirements.txt    # No external deps — documents Python 3.6+ requirement
├── SQL v1.sql          # Original MySQL schema (reference only, no longer used)
├── README.md           # Brief project description
├── CLAUDE.md           # This file
├── Map.png             # Hand-drawn map of the 17 game locations
├── ERD.jpg             # Entity Relationship Diagram (detailed)
└── erdplus-diagram.png # Alternative ERD visualization
```

There are no subdirectories, no modules, no test suite, no build system.

---

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Language | Python 3.6+ |
| Database | SQLite (file: `island.db`) |
| DB connector | `sqlite3` (Python stdlib) |
| UI | Console (stdin/stdout) |
| External deps | **None** — all stdlib |

---

## Running the Game

### Prerequisites

Python 3.6 or later. No other installation required.

### Start the Game

```bash
python3 "The Island.py"
```

On first run, `island.db` is created automatically in the same directory. No setup steps needed.

### Resetting the Game

Delete `island.db` and restart — the database is re-created from scratch:

```bash
rm island.db && python3 "The Island.py"
```

---

## Database Schema

**Database file**: `island.db` (SQLite, auto-created on first run)

### Table: `Location` (17 rows)

| Column | Type | Notes |
|--------|------|-------|
| ID | INTEGER | Primary key, 1–17 |
| Nimi | TEXT | Finnish name of location |
| Tekstit | TEXT | Description shown on entry (mutates as game progresses) |
| Extratekstit | TEXT | Alternative text for special events |

Key locations: Boat (1, start), Docks (2), Abandoned House (3), Town Hall (9), Bar (7), Graveyard (12), Church (16), Haunted House (11), Victory (17, end).

### Table: `Player` (1 row, always Player_ID=1)

| Column | Type | Notes |
|--------|------|-------|
| Player_ID | INT | Always 1 |
| location_ID | INT | FK → Location.ID; current position |

### Table: `Items` (8 rows)

| Column | Type | Notes |
|--------|------|-------|
| Item_ID | INT | 1–8 |
| Item_Name | varchar(50) | Note, Crowbar, Gold, Town Hall key, Shovel, House key, Silver key, Gasoline |
| Pickup_able | INT | Boolean flag (not used in game logic) |
| Player_ID | INT | NULL = not collected; 1 = in inventory |
| location_ID | INT | Location where item is found |
| examine | varchar(400) | Text shown when player examines item |

### Table: `Siirtymä` (Finnish: "Movement", 34 rows)

| Column | Type | Notes |
|--------|------|-------|
| From_ID | INT | Source location |
| Direction | varchar | north/south/east/west |
| To_ID | INT | Destination location |
| Available | bool | 0 = locked, 1 = passable |

Locked passages that unlock during gameplay:
- `(6→7)` Bar door: unlocked by using Crowbar at location 6
- `(5→9)` Town Hall: unlocked by using Town Hall key at location 5
- `(4→3)` Abandoned House: unlocked by using House key at location 4
- `(12→16)` Church: unlocked by using Silver key at location 12
- `(12→11)` Haunted House: unlocked by picking up Gold (re-locked after ghost encounter)
- `(1→17)` Escape: unlocked by using Gasoline at location 1

---

## Game Logic Architecture

The game is **entirely procedural** — no classes, no objects. All state lives in MySQL, queried on every action.

### Execution Flow

```
startup → introfunc() → current() → main while loop
  ↓
  read playerlocstr from DB each iteration
  ↓
  if location == 11 (Haunted House): ghost_encounter()
  else: read userinput → dispatch to handler function
```

### Core Functions

| Function | Lines | Purpose |
|----------|-------|---------|
| `myprint(jono)` | 15–30 | Word-wrap text to 80-char lines |
| `sleep03()` / `sleep01()` | 34–41 | Dramatic timing pauses |
| `introfunc()` | 44–99 | ASCII art intro screen |
| `victory()` | 102–124 | ASCII art victory screen + quit |
| `current()` | 127–132 | Print current location description from DB |
| `movement()` | 135–186 | Handle directional navigation |
| `take()` | 194–263 | Pick up items |
| `examine()` | 266–308 | Examine items in inventory |
| `use()` | 311–405 | Use items (unlocks doors, etc.) |
| `inventory()` | 408–422 | List collected items |
| `boat()` | 425–443 | Drive motorboat to escape |
| `commands()` | 446–450 | Print help text |
| `ghost_encounter()` | 500–518 | Boss encounter at Haunted House |
| `game()` / `round()` | 493–491 | Dice-rolling minigame |

### Global State

The variable `userinput` is a module-level global set in the main loop and read by handler functions (`movement()`, `take()`, `examine()`, `use()`). Similarly, `playerlocstr` is refreshed each loop iteration from the DB.

---

## Command Reference

Commands are matched as exact lowercase strings (no regex, no fuzzy matching).

| Category | Commands |
|----------|----------|
| Movement | `north` / `n` / `go north`, `south` / `s`, `east` / `e`, `west` / `w` |
| Take item | `take <item>`, `pickup <item>`, `pick-up <item>`, `get <item>`, `loot <item>` |
| Examine item | `examine <item>`, `inspect <item>`, `check <item>`, `read <item>` |
| Use item | `use <item>`, `unlock <target>`, `dig with shovel`, `pour gasoline`, etc. |
| Inventory | `inventory`, `i`, `bag`, `bags`, `keys`, `items` |
| Boat escape | `use boat`, `drive boat`, `launch boat`, `start boat`, `use motorboat`, etc. |
| Help | `help`, `commands` |

Item names recognized: `note`/`letter`, `crowbar`, `gold`/`coins`, `town hall key`/`townhall key`, `shovel`, `house key`, `silver key`, `gasoline`/`gas`.

---

## Puzzle / Progression Guide

The intended solution path:
1. **Boat (1)** → Take Note → Go north
2. **Docks (2)** → Go north to Road5 (5)
3. **Road5 (5)** → Go east to Road6 (6)
4. **Road6 (6)** → Go north → Road10 (10) → Road14 (14) → Old Barn (15)
5. **Old Barn (15)** → Take Crowbar → Go back to Road6 (6)
6. **Road6 (6)** → `use crowbar` → Go east into Bar (7)
7. **Bar (7)** → Take Gold → Go back west to Road5 (5)
8. **Road5 (5)** → Go west to Road4 (4) → Go north to Road8 (8) → Go north to Graveyard (12)
9. **Graveyard (12)** → Go west (requires Gold) → Haunted House (11)
10. **Haunted House (11)** → Win dice game → Receive Town Hall key → Return to Graveyard (12)
11. **Graveyard (12)** → Go east → Road13 (13) → back to Road5 (5) via south roads → Go north → Town Hall (9) — wait, use Town Hall key first at Road5
12. **Road5 (5)** → `use town hall key` → Go north to Town Hall (9)
13. **Town Hall (9)** → Take Shovel → Go south to Road5 (5) → back to Graveyard (12)
14. **Graveyard (12)** → `dig with shovel` → Find House key → Go west to Road4 (4) → `use house key`
15. **Abandoned House (3)** → Take Silver key → Go east to Graveyard (12)
16. **Graveyard (12)** → `unlock church` → Go north to Church (16)
17. **Church (16)** → Take Gasoline → Go south to Graveyard → south → south → south to Docks (2) → south to Boat (1)
18. **Boat (1)** → `use gasoline` → `use boat` → **Victory!**

---

## Known Issues

### No Tests

No testing framework exists. There are no unit tests, integration tests, or test files.

### Mixed Languages

Variable names, comments, database column names, and table names mix English and Finnish (e.g., `Siirtymä`, `Nimi`, `Tekstit`, `käytetty`). This makes the code harder to maintain for non-Finnish speakers.

### Previously Fixed

- **SQL injection**: All queries now use parameterized `?` placeholders via `sqlite3`.
- **Hardcoded credentials**: Removed — SQLite needs no credentials.
- **Missing `db.commit()`**: All UPDATE statements now commit explicitly.
- **Available check bug**: `movement()` now filters by both `From_ID` and `To_ID`.

---

## Code Conventions (as-is)

These are the conventions used in the existing code. Follow them when making changes to maintain consistency:

- **Functions**: `snake_case` (e.g., `myprint`, `ghost_encounter`)
- **Variables**: mostly `snake_case`; string conversions often suffixed with `str` (e.g., `playerlocstr`, `valuestr`)
- **DB queries**: raw string SQL via `cur.execute()`; fetch results as list comprehensions
- **Command matching**: `userinput.lower() in (tuple, of, strings)` — add new commands to both the dispatch tuple in the main loop AND the if-elif chain inside the handler function
- **Location IDs**: compared as strings (e.g., `playerlocstr == '6'`), not integers
- **No classes or OOP patterns** — everything is procedural and global

---

## Adding New Features

### New Location

1. Insert a row into `Location` with a new ID
2. Insert rows into `Siirtymä` for each connection to/from the new location
3. Update `movement()` if any special messages are needed for blocked passages
4. Update the `Map.png` diagram

### New Item

1. Insert a row into `Items` with a new `Item_ID` and `Item_Name`
2. Add pickup commands to the `elif` chain in `take()` AND to the dispatch tuple in the main loop (lines 554–560)
3. Add examine commands to `examine()` AND the dispatch tuple (lines 564–569)
4. Add use commands to `use()` AND the dispatch tuple (lines 573–577) if the item is usable
5. Add any side effects (door unlocking, location text changes) inside the handler

### Resetting Game State

Delete `island.db` and restart — the database is re-seeded automatically:

```bash
rm island.db && python3 "The Island.py"
```

---

## Git Workflow

- **Main branch**: `main`
- **Development branch**: Create feature branches off `main`
- **Remote**: `http://local_proxy@127.0.0.1:33235/git/blurryxd/islandthegame`

Push with:
```bash
git push -u origin <branch-name>
```

---

## File Notes

- `The Island.py` filename has a space — always quote it: `python3 "The Island.py"` or `python3 The\ Island.py`
- The `Siirtymä` table name contains a non-ASCII character (ä). Python's `sqlite3` handles this correctly with UTF-8 source files.
- `SQL v1.sql` is kept as reference documentation for the original schema. The game no longer uses it — the schema is embedded in `init_db()` at the top of `The Island.py`.
- `island.db` should be added to `.gitignore` (it is the live game state and will differ per player).
