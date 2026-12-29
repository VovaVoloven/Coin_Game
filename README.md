# Coin Collector

A 2D arcade game in Python and Pygame: collect sugar to score and speed up, dodge hot caramel, and complete objectives for rewards.

Solo personal project, built from scratch in April–May 2025 (original commits are under my previous GitHub account, DeadWatch0) and tidied up in September 2026.

## Gameplay

Pick a character in the lobby, then collect as much sugar as you can before your health runs out. You start with 100 health and 5 sugars on screen. The room is an oven that keeps heating up: after 10 calm seconds the sugar starts to melt, and 3 seconds later whatever is left turns into puddles of hot caramel. After 5 hot seconds the room cools down, and 1 second later the caramel is gone and fresh sugar appears. The edges of the screen glow from yellow to red as it heats up, and fade as it cools.

| Item | Effect |
|---|---|
| Sugar | +1 collected, or +5 as crystal sugar during a super rush; raises your sugar rush by 10, which makes you faster; a new one appears while the oven is calm |
| Hot caramel | −35 health; the puddle disappears and a health potion appears |
| Health potion | +35 health, up to your maximum |
| Max-health potion (from chest) | +35 maximum health and a full heal |
| Slow-down potion (from chest) | Lowers your sugar rush by 30, which slows you down |
| Chest | Appears when you complete the objective (collect 10 sugars); opening it scatters its rewards around it |

When health reaches zero, the game-over screen shows your final and best scores, then returns you to the lobby.

Your sugar rush drains over time, and faster while you move. At 0, and from 95 up, you lose 20 health per second. From 75 up you are in a super rush, which lasts until you drop to 65. For 10 seconds after that, your sugar rush cannot go above 75, and each sugar that takes it to that limit makes the wait 1 second longer.

## Controls

| Action | Input |
|---|---|
| Move | WASD or arrow keys |
| Change character (lobby) | Click the left / right buttons |
| Start (lobby) | Click Start |
| Back to lobby / quit (in game) | Buttons in the top-right corner |
| Show or hide movement and oven stats (in game) | F3 |
| Spawn a slow-down potion / add 10 to the sugar rush (stats showing) | P / C |

## Running it

Requires Python 3.10 to 3.13 and pygame 2.6.1 (pinned in `requirements.txt`). On Windows, pygame 2.6.1 has no prebuilt package for Python 3.14, so installing it there fails.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

## Building a Windows executable

```bash
pip install pyinstaller
pyinstaller CoinGame.spec
```

This produces `dist/CoinGame.exe`: a single file with all assets bundled and no console window. PyInstaller builds for the operating system it runs on, so build on Windows to get a Windows executable.

## Save data

- **Location:** the high score is stored as JSON in `~/.coin_game/save_data.json` (on Windows, `C:\Users\<you>\.coin_game\`).
- **When it saves:** when a run ends with a new record, whether by game over, the Lobby or Exit button, or closing the window.
- **Old saves:** a `save_data.json` next to the game from older versions is still read.
- **Damaged file:** a missing or corrupt save falls back to defaults with a warning instead of crashing.

## Architecture

The game is a small finite-state machine. Each state's handler runs its own loop and returns the next state.

```mermaid
stateDiagram-v2
    [*] --> LOBBY
    LOBBY --> PLAY: Start
    PLAY --> LOBBY: Lobby button / game over
    LOBBY --> QUIT: Exit or close window
    PLAY --> QUIT: Exit or close window
    QUIT --> [*]
```

`main.py` starts the game from the main folder. The rest of the code is in the `overdough` package:

| Folder | Module | Responsibility |
|---|---|---|
| main folder | `main.py` | Entry point; wires states to handlers and runs the state machine |
| `overdough/` | `settings.py` | Window, asset paths, shared game state, sprite groups, objective setup |
| | `persistence.py` | JSON save and load |
| | `fsm.py` | Minimal state machine |
| `overdough/screens/` | `lobby.py` | Character-selection screen |
| | `level.py` | Game loop (60 FPS, delta-time based) |
| | `game_over.py` | Game-over screen |
| `overdough/gameplay/` | `character.py` | The player's movement, sugar rush and health |
| | `game_elements.py` | `Obstacle` base class with a shared `spawn()`; sugar, caramel, potions, chest |
| | `oven.py` | The oven room: its cycle of calm, warning, heat and cooling, which melts the sugar |
| | `objective.py` | Objective system and `ObjectiveManager` |
| | `collisions.py` | Spatial-hash broad phase, then exact rectangle checks |
| | `effects.py` | Full-screen effects drawn over the game: the super rush flash and filter, and the glowing edges |
| `overdough/ui/` | `hud.py` | Score, health and sugar rush display on its panel |
| | `button.py` | Clickable buttons for the lobby and the level |
| | `preview_sprite.py` | Character preview in the lobby |

## Implementation notes

- **Movement physics:**
  - Key input sets a direction; the cookie accelerates towards a top speed that depends on the sugar rush.
  - Releasing the keys applies exponential damping, and velocity is zeroed at the screen edges.
  - All movement is scaled by delta time, so it's frame-rate independent.
- **Collision detection:**
  - Every frame, items are added to every spatial-hash cell they overlap. Cells are as large as the character's longest side, so checking the cells under its four corners covers its whole body, whatever the skin's size.
  - Only items in those cells get an exact rectangle test.
- **Spawning:** random placement retries up to 20 times to avoid overlapping existing sprites, with a fallback position if the screen is crowded.
- **Reward grace frame:** potions dropped by the chest can't be collected in the same frame they appear.
- **Cached HUD text:** text is only re-rendered when a value changes.
- **Objectives:**
  - Each objective pairs a check function with a reward callback, and `ObjectiveManager` runs them in sequence.
  - Factories exist for "collect N sugars" and "survive N seconds" objectives.
- **Path handling:** asset paths start from the main folder, or from PyInstaller's bundle directory, so the game runs from any working directory and as a frozen executable.

## Development notes

Bugs and plans are tracked in [GitHub Issues](https://github.com/VovaVoloven/Coin_Game/issues).

The repo's Claude Code settings deny AI edits to the Python source files and ask before running PyInstaller, so any AI assistance stays advisory.

## Art

The pixel art in `assets/images/` was made for this game with AI assistance (Claude), replacing earlier placeholder images. It uses 4-pixel blocks, or 2-pixel blocks for the Lobby and Exit buttons and the HUD. `assets/fonts/hud_font.ttf` is a pixel font made the same way, and it is only sharp at sizes that are multiples of 10.

| Folder in `assets/images/` | Holds |
|---|---|
| `characters/` | The characters. The lobby offers the cookie and the tower |
| `items/` | Sugar, caramel, potions and the chest |
| `ui/` | The buttons and the HUD panel |
| `backgrounds/` | The floors: `floor_tray.png` for the oven room, `floor_stone.png` for the lobby |

An image's size sets its hit area, so keep a replacement image the same size as the original. The other characters and floors are extras that the game does not load yet. `sugar_crumble.png`, `sugar_melt.png` and `crystal_melt.png` are sprite sheets of 17 frames side by side, each the size of `sugar.png`. They show crystals crumbling into white sugar, and both kinds of sugar melting into caramel.
 