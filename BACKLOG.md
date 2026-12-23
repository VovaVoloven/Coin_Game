# Backlog

Audited on 23 December 2026 against `main` at `72da655`. Updated the same day for the pixel art set (`63bf7f9`), which changed no game code.

- **Confirmed** means reproduced with a headless script or traced through the full code path. **Suspected** means it still needs the check described.
- **Effort:** S is under 30 minutes, M is one evening, L is longer.
- Causes and fixes are left out on purpose.

## Now

Work on these one at a time, in this order. Each has its own project thread waiting for Vova's first answer.

1. **B3**, items passing through the tower
2. **B8**, then **B7**, the hidden quit spot and the high score display

After those, the suggested next bug is **B2**.

## Bugs, ranked by effect on the player

| ID | Bug (what the player sees) | Location | Status | Severity | Effort |
|---|---|---|---|---|---|
| B2 | After the first chest there are no more objectives; "Objective Completed!" stays on screen for the rest of the run | `objective.py`, `ObjectiveManager`; `settings.py`, `init` | Confirmed | High | M |
| B3 | The tower sometimes passes straight through bombs and coins | `collisions.py`, `SpatialHash.query` | Confirmed | High | S |
| B4 | Opening the chest usually makes you drink the slow-down potion at once, with no chance to avoid it | `game_elements.py`, `Chest.on_collision` / `RewardMixin` | Confirmed | Medium | S |
| B5 | Moving diagonally into a wall cuts your speed sharply | `character.py`, `Character.update` | Confirmed (whether it feels wrong needs a playtest) | Medium | M |
| B6 | A replacement bomb can appear right next to you | `game_elements.py`, `Obstacle.spawn` | Suspected (distances measured, unfairness needs a playtest) | Medium | S |
| B7 | "High" on the HUD starts at 0 and always equals your score | `hud.py`, `HUD.draw` | Confirmed | Medium | S |
| B8 | After a game over, an invisible spot at the top right of the lobby quits the game | `level.py`, `level_loop` | Confirmed | Medium | S |
| B9 | Some damaged save files crash the game, at launch or at the game-over screen | `persistence.py`, `load`; `settings.py`, `save_high_score` | Confirmed | Medium | S |
| B10 | A click during the game-over screen acts on the lobby afterwards, and can start a new run | `game_over.py`, `show_game_over` | Confirmed | Low | S |
| B11 | The chest appears off-centre, and can open on you before you see it | `settings.py`, `reward_collect_50` | Confirmed | Low | S |
| B12 | Starting bombs and coins can be partly hidden behind the Lobby and Exit buttons | `level.py`, `level_loop` | Confirmed | Low | S |
| B13 | Scrolling or right-clicking over a button presses it | `game_elements.py`, `Button.handle_event` | Confirmed | Low | S |
| B14 | Bombs can hurt you when the pictures do not touch | `collisions.py`, `check_collisions` | Confirmed (rectangles are the documented design) | Low | M |
| B15 | Dragging the window while holding a movement key may teleport you | `level.py`, `level_loop`; `character.py`, `update` | Suspected | Low | S |
| B16 | The window title says "pygame window" | `settings.py`, `init` | Confirmed | Low | S |

### Evidence and how to see each one

- **B2:** Three test objectives were registered and all their targets were met; only the first one fired. For the design of the fix: in Vova's playtest with the debug keys, 20 to 30 coins' worth of speed took two or three slow-down potions to bring back under control, but a run gives only one chest.
- **B3:** The tower missed 12% of random bomb overlaps and 16% of coin overlaps. Moving sideways, it passed completely through a bomb in 10% of tested positions. The cookie missed none. To see it, pick the tower and let a bomb or coin meet the middle of its side.
- **B4:** In simulated straight-line approaches, the slow-down potion was taken in 76% to 95% of openings, typically 1 frame after the chest opened (5 to 9 frames when approaching from above).
- **B5:** At 10 coins, holding Right and Down along the right wall gives about 430 px/s, against 1300 px/s for Down alone. To check the feel, collect 10 coins and try both.
- **B6:** Over 1,500 spawns, the nearest bomb was 5 px away, 6% were within 50 px and 14% within 100 px. At 10 coins you cover 100 px in under 0.1 s. To confirm, play five runs and count the hits you had no time to avoid.
- **B7:** With a saved record of 42, the HUD showed "High: 0", then "High: 3" at 3 points.
- **B8:** End a run, then click the empty background at about (1235, 60) in the lobby.
- **B9:** A file that is not valid UTF-8 crashes at launch. A `high_score` of `null` or text loads, then crashes at game over. Truncated, empty and non-dictionary files are handled correctly.
- **B10:** Click where the Start button will be while "GAME OVER" is showing.
- **B11:** The chest's centre is (701, 409); the screen's centre is (637, 345). About 11% of random cookie positions already touch the chest when it appears.
- **B12:** In 7.5% of simulated starts an item overlapped a button; in 2.7% it was a bomb.
- **B13:** Reproduced with simulated wheel and right-button events on Start and Exit.
- **B14:** With the new art, no visible pixels touch in 28% of overlapping cookie and bomb positions, and 20% for the tower. With the old art it was 25% and 10%.
- **B15:** A simulated 1-second frame moved the player across the screen and past a bomb without a hit. To confirm on Windows, hold a movement key while dragging the title bar for a second.
- **B16:** Look at the title bar.

## Later, after the bug fixes

### L1: Switch the project to uv

**Goal:** manage Python, the virtual environment and the dependencies with uv. Vova does this personally, as practice. Effort: M.

**Where it stands now**

- `requirements.txt` has one line, `pygame==2.6.1`. There is no `pyproject.toml` or lock file.
- PyInstaller is only mentioned in the README, with no version, so two builds could use different versions.
- The README asks for "Python 3" without saying which versions work.

**What to learn**

- What `pyproject.toml` is for, and how it differs from a lock file. Which one do you edit, and which do you commit?
- The difference between a dependency the game needs to run and one you only need to build it. Which kind is PyInstaller?
- How uv chooses a Python version, and how to pin one. pygame 2.6.1 has ready-made 64-bit Windows packages for Python 3.6 to 3.13 only, so 3.14 is a trap to avoid.
- Whether a flat folder of scripts like this one should be set up as an application or as an installable package.
- What `uv run` does for you that activating `.venv` did by hand.

**Done when**

- [ ] A fresh clone in a new folder runs the game using only uv, with pygame at 2.6.1.
- [ ] The lock file is committed and `.venv` is still ignored.
- [ ] The PyInstaller build from `CoinGame.spec` still works on Windows: `CoinGame.exe` opens, shows its images, and keeps a high score after a restart. Build it once before the switch too, so you have something to compare with.
- [ ] You have decided whether `requirements.txt` stays. Two dependency lists can drift apart.
- [ ] The README's setup and build sections match the new steps. Claude drafts this text.

**Start here:** the official uv guide [From pip to a uv project](https://docs.astral.sh/uv/guides/migration/pip-to-project/), then [Managing dependencies](https://docs.astral.sh/uv/concepts/projects/dependencies/). Do the switch in its own commit, with no game changes in it.

### L2: Use the extra art

The images are in the repository, but the game does not load them yet. Vova writes this code. Each image is the same size as the one it stands in for, so hit areas stay the same.

| Step | What the player gets | Images | Main files | Effort |
|---|---|---|---|---|
| 1. Characters | Slime, ghost and pumpkin in the lobby | `src/skins/` | `settings.py` | S |
| 2. Floors | Three more backgrounds: ember, frost and mossy | `src/backgrounds/` | `settings.py`, `level.py`, `lobby.py` | S |
| 3. Coins and bombs | Three more coin designs and a striped bomb | `src/coins/`, `src/bombs/` | `settings.py`, `game_elements.py` | M |

Start with the characters. To decide before steps 2 and 3: when does the floor change, and are the coin and bomb designs only decoration or do they mean something?

**Done when** each new image shows up in play, and the README's Art section no longer says it is not loaded.

## Ideas being considered

### I1: Make the tower a secret character

Vova is not sure the tower should stay a normal choice, and suggested a secret skin or easter egg. This is not decided.

- **Do first:** L2 step 1, because without the tower the lobby has only the cookie. B3 also still needs fixing, because a secret tower has the same collision bug.
- **To decide:** whether to do it at all, how the player unlocks the tower, and whether the unlock is remembered after closing the game.

## Decision for Vova

- **D1:** Leaving a run early loses a new record. The README documents this, so it is not listed as a bug. Keep it or change it?

## Code quality

- **Q1:** `make_survive_objective` counts time from when it is created, not from the start of the run. Nothing uses it yet, but it will matter if B2 leads to a survival objective.
- **Q2:** The current state is stored twice, in `settings.GAME_STATE` and in `StateMachine.current`.
- **Q3:** Comments that do not match the code: `settings.py` says 50 coins (also in the name `reward_collect_50`) but the target is 10; the `SpatialHash.insert` and `query` docstrings describe top-left-corner hashing, but items go into every cell they overlap.
- **Q4:** Unused code: imports in `level.py`, `lobby.py` and `collisions.py`, `PreviewSprite.upgrade`, and `src/spikes.png`, which is also the only image left from the old art. The new images in the `src/` subfolders are not loaded yet either, but they are waiting for L2.
- **Q5:** Each random spawn loads its image from disk twice. It measured about 0.3 ms, so it is not urgent.

## README mismatches

Update each line once the related bug is settled, because the fix may make the README true.

| README says | What the code does | Related |
|---|---|---|
| Objectives run in sequence | Only the first one runs | B2 |
| Nothing is missed at cell corners; items near the player's corners are enough | The tower misses items | B3 |
| A corrupt save falls back to defaults | True for some kinds of damage only | B9 |
| Spawning avoids existing sprites | The chest and its potions do not check, and starting items ignore the buttons | B11, B12 |
| HUD text is only re-rendered when a value changes | The objective text is re-rendered every frame | none |
| Movement is frame-rate independent | Nearly: a one-second hold and release covers 583 px at 30 FPS and 596 px at 144 FPS | none |

The save location in the README is correct.

## Not checked

- The PyInstaller build was not run. Reading the code, asset and save paths look correct for it.
- Nothing was played by hand, so difficulty and controls still need a playtest.

## Done

- **B1**, the slow-down potion (PR #4, 23 December 2026). At 10 coins it cut top speed from 1300 to 195 px/s; now it cuts it to 780, and the speed holds steady. Checked with a headless script at 0 to 40 coins and with up to four potions in a row. Vova played it with the debug keys and kept the cut at 40%.
- **I2**, the debug overlay (PR #5, 23 December 2026). F3 shows live movement stats. While it is showing, P spawns a slow-down potion and C adds 10 coins' worth of speed without changing the score.
- **Q6**, named movement numbers (PR #6, 23 December 2026). `Coin` and `ReduceSpeedPotion` own the strength of their effects, and `Character` owns its starting values and limits. Thrust and max speed gains can now be tuned separately. Speeds in play are unchanged.
