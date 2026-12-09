#!/usr/bin/env python3
"""TGM identity for the shared ZN-2 compiled player packager."""
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'sonyzn2/tools'))
from package_player import main

if __name__ == '__main__':
    raise SystemExit(main(default_root=root, default_exe='TGMRecomp', default_target='tgm-runtime'))
