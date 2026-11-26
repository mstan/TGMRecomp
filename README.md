# Tetris: The Grand Master

ZN-2 native recompilation consumer for the verified `tgmj` set. This repository
owns title identity, discovery and packaging and pins the shared `sonyzn2`
engine, which pins PSXRecomp. The current state is bring-up, not playable.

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

Generated code, original inputs and private game data stay outside Git. Native
BIOS/game execution, the recomp-ui launcher, LLE audio and the owner QA handoff
remain in progress. See the engine's board audit for its undumped-MCU protocol
model qualification.
