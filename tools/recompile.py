#!/usr/bin/env python3
"""TGM ROM-set to native C entry point; the shared engine owns generation."""
from pathlib import Path
import sys

root = Path(getattr(sys, '_MEIPASS', Path(__file__).resolve().parents[1]))
if not getattr(sys, 'frozen', False):
    sys.path.insert(0, str(root/'sonyzn2/tools'))
from zn2_codegen import main

if __name__ == '__main__':
    raise SystemExit(main(default_manifest=root/'board.toml', default_recipe=root/'codegen/modules.json'))
