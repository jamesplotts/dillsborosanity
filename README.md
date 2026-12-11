# Dillsboro Sanity

**Download:** [railroadermods.com/mod/dillsborosanity](https://railroadermods.com/mod/dillsborosanity) (virus-scanned releases), or install and keep it updated with the [Switchyard mod manager](https://github.com/jamesplotts/switchyard).

Mod Catalog: https://jamesplotts.github.io/railroader-mods/#mod=dillsborosanity

A track and facility layout mod for Railroader 0.6 (Maintenance of Way) that restores through-service fueling at the Dillsboro Engine Service facility.

## What it changes

All new tracks belong to track group `db-engsvc` (while both halves of the split mainline remain in `sy-db`), so the layout unlocks cleanly with the Dillsboro Engine Service milestone and works directly on completed saves:

- **Mainline tie-in**: Extends the west bypass track (`S8wo` from `N5lw`) north and ties it into the mainline (`Ssb4`) with a new switch, turning the west side of the engine facility into a full through track usable from either direction without reversing.
- **Fueling & water on the through track**: Moves the Dillsboro coaling tower, water stand, and diesel fueling stand from the middle turntable lead (`Sp66`) over to the through track (`Scfr`).
- **Dedicated coal, diesel & delivery supply spur**: Adds a new switch off the leftmost turntable lead (`Stky0fpwg`) feeding a ~51 m parallel supply spur at exact 9.5 m spacing beside the moved coaling tower and diesel stand, with updated `dillsboro-coaling-tower`, `dillsboro-diesel-stand`, and `delivery` (Dillsboro Engine Service Delivery, plus repair-parts unloading) spans at the far end of the spur so delivered boxcars never block the through track.
- **Old repair track removal**: Deletes the old inner repair stub (`S5eb` and `N1ch`/`Ng20`) beside the through track, and reuses segment ID `Sa4s` for the second new repair track so the vanilla `starter-dbs2` marker resolves cleanly with no startup warning.
- **Two new long repair tracks**: Keeps the old right-side coal supply lead intact into the turntable and branches two new parallel repair tracks off `Ntky01033` along the far (east) side of the turntable and roundhouse, providing ~98 m (`dbes-repair1`) and ~86 m (`dbes-repair2`) of usable repair span with a terrain/tree-clearing mask.

## Changes

- **0.1.0:** initial release.

## Install

Copy `Info.json`, `Data/`, and `Scripts/` into `Documents\Railroader\Mods\DillsboroSanity\` (or `ModDev\DillsboroSanity\`), then enable **Dillsboro Sanity** under **Mods** on the main menu. It is a pure data mod and does not require "Allow Unsafe DLL Mods".

Before loading an existing save for the first time with this mod enabled, move any cars or locomotives off:
- The mainline (`Ssb4`) past the roundhouse
- The deleted inner repair stub (`S5eb` / `Sa4s`)
- The leftmost turntable lead (`Stky0t4nv` / `Stky0fpwg`)

## How it works

`Scripts/Data.rl` merges `Data/Map.json` into the base map at load time. All new nodes, segments, and objects use `jamesplotts/dillsborosanity/...` IDs. `tools/` contains the Python scripts used to compute the curves (`design.py`), verify 3D switch frog geometry, clearances, and track spans (`frogcheck.py`), and render a plan view (`preview.py`).
