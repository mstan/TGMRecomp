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

## Generate native code

The developer executable accepts the same three original inputs as recomp-ui:

```text
TGMRecompiler.exe --bios coh3002c.zip --game tgmj.zip --qsound dl-1425.bin --output generated
```

It validates and decodes the originals, then emits the native BIOS and guarded
kernel/game C. It needs no manual extraction, private boot captures or installed
Python. `--verify-only` checks all inputs and module identities without output.
Use a fresh output directory; generated images and guest source remain private.
The resulting `generated/bios` and `generated/native/overlays_static.c` match
this consumer's CMake defaults. A host C/C++ toolchain is needed to build the
game afterwards. The game stays LLE first.

Source users can run `python tools/recompile.py` with these arguments and
`--tools-dir <engine-native-emitters>`. Build/package instructions are in the
engine's [developer guide](sonyzn2/docs/RECOMPILER.md); the consumer wrapper
`tools/package_recompiler.py` produces `TGMRecompiler.exe` with its title recipe.

Clone with `git clone --recurse-submodules git@github.com:mstan/TGMRecomp.git`.
Access to the private engine, PSX integration and UI repositories is required.
