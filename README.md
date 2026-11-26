# Tetris: The Grand Master

ZN-2 native recompilation consumer for the verified `tgmj` set. This repository
owns title identity, discovery and packaging and pins the shared `sonyzn2`
engine, which pins PSXRecomp. Native BIOS startup and scripted single-player
gameplay are working. Complete mechanics, sound fidelity and player-facing
setup remain under qualification.

`board.toml` declares original member identities and ROM wiring. Supply your
own original COH-3002C BIOS archive, TGM archive and QSound DSP image. The engine's
`tools/rom_manifest.py` validates ZIP members or the selected original DSP file
and assembles private region images automatically; no manual retail extraction
is required. The original files are never modified.

```sh
python sonyzn2/tools/rom_manifest.py --manifest board.toml \
  --bios /path/to/coh3002c.zip --game /path/to/tgmj.zip \
  --qsound /path/to/dl-1425.bin --output .cache/roms
```

Generated code, original inputs and private game data stay outside Git. The
command above prepares validated input regions; it does not yet produce a
finished player build. The recomp-ui picker-to-play flow and owner QA handoff
remain in progress. The BIOS and sound processors use LLE; host-native HLE is
reserved for later opt-in providers. See the engine's
[validation](sonyzn2/docs/VALIDATION.md) for individual results and its
[board audit](sonyzn2/docs/BOARD_AUDIT.md) for the undumped-MCU protocol model
and other open accuracy gaps.
