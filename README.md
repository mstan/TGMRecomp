# Tetris: The Grand Master

ZN-2 native recompilation consumer for the verified `tgmj` set. This repository
owns title identity, discovery and packaging and pins the shared `sonyzn2`
engine, which pins PSXRecomp. Native BIOS startup and scripted single-player
gameplay, native input setup and current-build save/load are working.
Original double-clear/scoring and Game Over/restart checks also pass. Sound
fidelity, physical controls and individual owner acceptance remain under
qualification.

Run the built `TGMRecomp` application and select these original files in
recomp-ui:

1. The COH-3002C BIOS ZIP archive (`coh3002c.zip`).
2. The Japan TGM ZIP archive (`tgmj.zip`).
3. The QSound DSP firmware (`dl-1425.bin`, or a ZIP containing that image).

Continue to the launcher, configure controls, then choose Play. The application
validates the original member hashes, extracts the required data and applies
the board wiring automatically. No manual retail extraction or Python install
is needed to play. The original files are never modified.

Native EEPROM data is stored as `eeprom.nv` in the configured saves folder.
Save states are specific to the build that created them. Playable Replays is
a separate Mods feature, enabled by default; it currently records Player 1.

`board.toml` owns the supported input identities and wiring. For development,
the optional Python verifier can also prepare private input regions:

```sh
python sonyzn2/tools/rom_manifest.py --manifest board.toml \
  --bios /path/to/coh3002c.zip --game /path/to/tgmj.zip \
  --qsound /path/to/dl-1425.bin --output .cache/roms
```

Generated code, original inputs and private game data stay outside Git. The
command above prepares validated input regions; it does not produce a finished
player build. A verified local package and build-specific owner review scenarios
are prepared; individual human results remain pending. The BIOS and sound
processors use LLE; host-native HLE is reserved for later opt-in providers.
See the engine's
[validation](sonyzn2/docs/VALIDATION.md) for individual results and its
[board audit](sonyzn2/docs/BOARD_AUDIT.md) for the undumped-MCU protocol model
and other open accuracy gaps.

Prepared owner reviews use `tools/review.py` with a private build-specific
manifest and states. The native selector opens the game only after Load is
chosen, uses normal window/audio output, and keeps individual Pass, Bug found
and Deferred observations beside that manifest. Prepared states and review
notes do not belong in Git.
