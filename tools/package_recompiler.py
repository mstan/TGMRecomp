#!/usr/bin/env python3
"""Use the pinned engine's developer-tool packager with the TGM recipe."""
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
raise SystemExit(subprocess.call([sys.executable, str(root/'sonyzn2/tools/package_recompiler.py'),
    '--consumer', str(root), '--name', 'TGMRecompiler', *sys.argv[1:]]))
