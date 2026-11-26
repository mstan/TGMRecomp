#!/usr/bin/env python3
"""Stage an existing ZN-2 build without the PS1 packager's OpenBIOS policy."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tomllib
import zipfile

ROOT=Path(__file__).resolve().parents[1]
ENGINE=ROOT/'sonyzn2'
FRAMEWORK=ENGINE/'external/psxrecomp'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def git_head(path):
    return subprocess.check_output(['git','rev-parse','HEAD'],cwd=path,text=True).strip()

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--build-dir',type=Path,required=True)
    parser.add_argument('--stage',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--objdump',default='C:/msys64/mingw64/bin/objdump.exe')
    args=parser.parse_args()
    build=args.build_dir.resolve();stage=args.stage.resolve();output=args.output.resolve()
    if stage.exists() or output.exists():
        raise SystemExit('Preserving existing staging/output; choose fresh task-owned paths.')
    sys.path.insert(0,str(FRAMEWORK/'tools'))
    import package_title_release as shared
    stage.mkdir(parents=True)
    for name in ('TGMRecomp.exe','game.toml','board.toml','sonyzn2-board.json',
                 'TGMRecomp.execution.json','psx_game_version.txt'):
        shutil.copyfile(build/name,stage/name)
    shutil.copytree(build/'assets',stage/'assets')
    # Reuse the framework's exact build-catalog and execution-contract binding.
    for argv in (
        ['stage-mods','--build-path',str(build),'--stage',str(stage),'--runtime-target','tgm-runtime'],
        ['stage-execution','--binary',str(stage/'TGMRecomp.exe'),'--manifest',
         str(build/'TGMRecomp.execution.json'),'--output',str(stage/'EXECUTION_MANIFEST.json')]):
        subprocess.run([sys.executable,str(FRAMEWORK/'tools/release_stage.py'),*argv],check=True)
    licenses=stage/'licenses';licenses.mkdir()
    for notice in (FRAMEWORK/'runtime/licenses').iterdir():
        if notice.is_file(): shutil.copyfile(notice,licenses/notice.name)
    for source,name in (
        (ENGINE/'LICENSE','sonyzn2-LICENSE'),
        (ENGINE/'THIRD_PARTY_NOTICES.md','sonyzn2-THIRD_PARTY_NOTICES.md'),
        (ENGINE/'third_party/superzazu/LICENSE','z80-LICENSE'),
        (FRAMEWORK/'LICENSE','psxrecomp-LICENSE'),
        (FRAMEWORK/'PERMISSIONS.md','psxrecomp-PERMISSIONS.md'),
        (FRAMEWORK/'THIRD_PARTY_ATTRIBUTION.md','psxrecomp-THIRD_PARTY_ATTRIBUTION.md'),
        (FRAMEWORK/'lib/retcomm-rbengine/LICENSE','retcomm-rbengine-LICENSE'),
        (ROOT/'recomp-ui/LICENSE','recomp-ui-LICENSE'),
        (ROOT/'recomp-ui/src/third_party/imgui/LICENSE.txt','imgui-LICENSE.txt')):
        shutil.copyfile(source,licenses/name)
    for source,name in (
        (Path('C:/Users/Matthew/.local/share/retcomm/toolchains/cmake-clang-v1/latest/deps/share/licenses/SDL3/LICENSE.txt'),'SDL3-LICENSE.txt'),
        (Path('C:/msys64/mingw64/share/licenses/zlib/LICENSE'),'zlib-LICENSE.txt')):
        if not source.is_file(): raise SystemExit('Missing linked dependency notice: '+str(source))
        shutil.copyfile(source,licenses/name)
    for sub in ('fonts','img'):
        notice=ROOT/'recomp-ui/assets/common'/sub/'NOTICE.md'
        if notice.is_file(): shutil.copyfile(notice,stage/'assets'/sub/'NOTICE.md')
    (stage/'START_HERE.txt').write_text(
        'Tetris: The Grand Master — local LLE review build\n\n'
        'Run TGMRecomp.exe. In recomp-ui select your original coh3002c.zip,\n'
        'tgmj.zip and dl-1425.bin (or a ZIP containing that firmware). The app\n'
        'validates and prepares the data automatically, then enables Play.\n'
        'Use Controls for keyboard/controller assignment. Playable Replays is\n'
        'a separate default-on Mods feature and currently supports Player 1.\n\n'
        'Original files stay unchanged. Native EEPROM is saved as eeprom.nv;\n'
        'states are build-specific. Keep your saves/settings when updating.\n\n'
        'The BIOS, game CPU, Z80 and QSound DSP use original firmware/native\n'
        'execution. The undumped MCU uses the documented best-effort protocol\n'
        'model. sonyzn2-board.json records this and other open accuracy seams.\n'
        'Audio fidelity, physical controls and individual review cases remain\n'
        'under qualification. This local 4:3 baseline is not a public release.\n',encoding='utf8',newline='\n')
    packages=shared.staged_mod_ids(stage)
    shared.check_public_mod_packages(stage,packages)
    assert 'psx.integration.playable-replays' in packages
    replay=tomllib.loads((stage/'mods/bundled/psx.integration.playable-replays/1.0.0/manifest.toml').read_text(encoding='utf8'))
    assert next(f for f in replay['feature'] if f['id']=='playable-replays')['default_enabled'] is True
    # Shared payload_gates requires a PS1 OpenBIOS image. Keep its generic
    # exclusions here, and require that this arcade package contains no BIOS.
    for path in stage.rglob('*'):
        if path.is_symlink(): raise SystemExit('Unexpected package link: '+str(path))
        if not path.is_file(): continue
        relative=path.relative_to(stage)
        if (path.suffix.lower() in shared.DISC_SUFFIXES|{'.bin','.rom','.zip','.7z','.c','.cpp','.cc'}
                or path.name.lower() in shared.PERSONAL_NAMES
                or relative.parts[0].lower() in ('saves','generated','inputs','.inputs','cache','diagnostics')
                or any(part.startswith('zn2.qa.') for part in relative.parts)):
            raise SystemExit('Private/generated/input content in package: '+str(relative))
    imports=shared.windows_imports(stage/'TGMRecomp.exe',args.objdump)
    manifest=dict(kind='local-qa',human_acceptance='pending',binary_sha256=sha(stage/'TGMRecomp.exe'),
        source=dict(game=git_head(ROOT),sonyzn2=git_head(ENGINE),psxrecomp=git_head(FRAMEWORK),
                    recomp_ui=git_head(ROOT/'recomp-ui')),
        packaging_tool_sha256=sha(Path(__file__)),mods=packages,windows_imports=imports,
        files={p.relative_to(stage).as_posix():sha(p) for p in sorted(stage.rglob('*')) if p.is_file()})
    (stage/'PACKAGE_MANIFEST.json').write_text(json.dumps(manifest,indent=2),encoding='utf8',newline='\n')
    output.parent.mkdir(parents=True,exist_ok=True)
    temporary=output.with_suffix('.partial')
    if temporary.exists(): raise SystemExit('Preserving existing partial archive')
    with zipfile.ZipFile(temporary,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
        for path in sorted(stage.rglob('*')):
            if path.is_file(): archive.write(path,'TGMRecomp/'+path.relative_to(stage).as_posix())
    with zipfile.ZipFile(temporary) as archive:
        assert archive.testzip() is None
        for name,digest in manifest['files'].items():
            assert hashlib.sha256(archive.read('TGMRecomp/'+name)).hexdigest()==digest,name
        assert json.loads(archive.read('TGMRecomp/PACKAGE_MANIFEST.json'))==manifest
    temporary.replace(output)
    print(json.dumps(dict(artifact=str(output),sha256=sha(output),binary_sha256=manifest['binary_sha256'],
        files=len(manifest['files'])+1),indent=2),flush=True)

if __name__=='__main__': main()
