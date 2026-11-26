#!/usr/bin/env python3
"""Owner-operated native scenario selector; private state stays beside manifest."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import queue
import shutil
import socket
import subprocess
import threading
import time


def stamp():
    return datetime.now(timezone.utc).isoformat(timespec='milliseconds')


def save_json(path, value):
    temporary = path.with_suffix('.tmp')
    temporary.write_text(json.dumps(value, indent=2), encoding='utf8')
    temporary.replace(path)


class ReviewGame:
    def __init__(self, manifest, unattended=False):
        self.root = manifest.parent
        self.manifest = json.loads(manifest.read_text(encoding='utf8'))
        self.exe = self.root / self.manifest['exe']
        actual = hashlib.sha256(self.exe.read_bytes()).hexdigest()
        if actual != self.manifest['binary_sha256']:
            raise ValueError('Review build differs from the prepared scenarios.')
        self.process = None
        self.log = None
        self.paused = False
        self.port = None
        self.case = None
        self.unattended = unattended

    def command(self, cmd, **fields):
        with socket.create_connection(('127.0.0.1', self.port), timeout=2) as client:
            client.sendall((json.dumps(dict(id=1, cmd=cmd, **fields))+'\n').encode())
            reader = client.makefile('rb')
            while True:
                line = reader.readline()
                if not line:
                    raise OSError('Runtime connection closed.')
                if not line.strip():
                    continue
                result = json.loads(line)
                if result.get('event') or result.get('connected'):
                    continue
                if result.get('ok') is False:
                    raise ValueError(str(result))
                return result

    def close(self):
        if self.process and self.process.poll() is None:
            try:
                self.command('quit')
            except (OSError, ValueError):
                # Shutdown can close the transport before its acknowledgement.
                # Still let the owned runtime flush EEPROM and exit normally.
                pass
            self.process.wait()  # Normal owned-child shutdown; no total-run cutoff.
        self.process = None
        if self.log:
            self.log.close()
            self.log = None

    def pause(self):
        if not self.paused:
            result = self.command('host_pause', on=1)
            if result.get('depth', 0) < 1:
                raise ValueError('Runtime did not acknowledge pause.')
            self.paused = True

    def play(self):
        if self.paused:
            self.command('host_pause', on=0)
            self.paused = False

    def start(self, case):
        self.close()
        self.case = case
        runtime = self.root / 'sessions' / case['id']
        runtime.mkdir(parents=True, exist_ok=True)
        cards = runtime / 'saves'
        cards.mkdir(exist_ok=True)
        for folder in ('appdata', 'localappdata'):
            (runtime/folder).mkdir(exist_ok=True)
        if case.get('state'):
            source = self.root / case['state']
            if hashlib.sha256(source.read_bytes()).hexdigest() != case['state_sha256']:
                raise ValueError('Prepared state identity changed.')
            target = cards / 'COH-3002C' / 'state_80010008_slot00.pst'
            target.parent.mkdir(exist_ok=True)
            shutil.copyfile(source, target)
        with socket.socket() as probe:
            probe.bind(('127.0.0.1', 0))
            self.port = probe.getsockname()[1]
        env = os.environ.copy()
        for key in list(env):
            if key.startswith(('SDL_', 'PSX_', 'ZN2_', 'LNG_')):
                env.pop(key)
        env.update(APPDATA=str(runtime/'appdata'), LOCALAPPDATA=str(runtime/'localappdata'),
                   PSX_DEBUG_SERVER='1', PSX_BIOS_HLE='0', PSX_INTERNAL_RESOLUTION='native')
        argv = [str(self.exe), '--game', str(self.exe.parent/'game.toml'),
                '--memcard-dir', str(cards), '--debug-port', str(self.port)]
        if self.unattended:
            argv += ['--hidden-window']
            env['SDL_AUDIODRIVER'] = 'dummy'
        if case.get('launcher'):
            argv += ['--launcher']
        else:
            argv += ['--no-launcher']
            for name, path in self.manifest['inputs'].items():
                argv += ['--board-input', name+'='+path]
        if case.get('state'):
            # --load-state is an unattended capture mode. The normal slot
            # request preserves native window, physical input and real audio.
            env['PSX_LOAD_SLOT'] = '0'
        if case.get('rewind'):
            env['PSX_REWIND'] = '1'
        self.log = (runtime / ('runtime-'+datetime.now().strftime('%Y%m%d-%H%M%S')+'.log')).open('wb')
        self.process = subprocess.Popen(argv, cwd=runtime, env=env,
            stdout=self.log, stderr=subprocess.STDOUT,
            creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        self.paused = False
        while self.process.poll() is None:
            try:
                if case.get('state'):
                    status = self.command('savestate_status')
                    if status.get('last_op') != 'load' or status.get('pending'):
                        time.sleep(.05)
                        continue
                    if status.get('last_ok') != 1:
                        raise ValueError('Prepared state was refused: '+str(status))
                self.pause()
                self.command('clear_input')
                return self.capture('loaded')
            except OSError:
                time.sleep(.05)  # Request readiness is not a startup deadline.
        raise RuntimeError('Game exited during setup; see its private runtime log.')

    def capture(self, label):
        folder = self.root/'captures'
        folder.mkdir(exist_ok=True)
        filename = datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'-'+self.case['id']+'-'+label+'.png'
        target = folder/filename
        result = self.command('screenshot_file', path=str(target))
        return dict(screenshot=str(target.relative_to(self.root)),
                    frame=self.command('frame'), screenshot_result=result)


def run_ui(manifest):
    import tkinter as tk
    from tkinter import ttk, messagebox
    game = ReviewGame(manifest)
    path = game.root/'observations.json'
    notes = json.loads(path.read_text(encoding='utf8')) if path.exists() else dict(
        version=1, binary_sha256=game.manifest['binary_sha256'], scenarios={})
    if notes['binary_sha256'] != game.manifest['binary_sha256']:
        raise ValueError('Preserving observations belonging to a different build.')
    window = tk.Tk()
    window.title('Tetris: The Grand Master — Review')
    window.geometry('760x740')
    body = ttk.Frame(window, padding=16)
    body.pack(fill='both', expand=True)
    ttk.Label(body, text='Tetris: The Grand Master', font=('Segoe UI', 16, 'bold')).pack(anchor='w')
    ttk.Label(body, text='Select a case, then Load. The game opens only when you start it.').pack(anchor='w', pady=6)
    cases = game.manifest['scenarios']
    listing = tk.Listbox(body, height=7, exportselection=False, font=('Segoe UI', 11))
    listing.pack(fill='x')
    for case in cases:
        listing.insert('end', case['title'])
    listing.selection_set(0)
    description = tk.StringVar()
    status = tk.StringVar(value='No game launched. Normal window and audio are used for review.')
    history = tk.StringVar()
    ttk.Label(body, textvariable=description, wraplength=720, justify='left').pack(anchor='w', pady=10)
    controls = ttk.Frame(body)
    controls.pack(fill='x')
    ttk.Label(body, text='Notes for this individual case:').pack(anchor='w', pady=(12, 3))
    text = tk.Text(body, height=7, wrap='word', font=('Segoe UI', 11))
    text.pack(fill='both', expand=True)
    verdicts = ttk.Frame(body)
    verdicts.pack(fill='x', pady=8)
    ttk.Label(body, textvariable=history, wraplength=720).pack(anchor='w')
    ttk.Label(body, textvariable=status, wraplength=720, foreground='#174e7a').pack(anchor='w', pady=8)
    ttk.Label(body, text=game.manifest.get('controls', ''), wraplength=720).pack(anchor='w')
    active = [None]
    busy = [False]
    events = queue.Queue()

    def draft():
        if active[0]:
            notes['scenarios'].setdefault(active[0]['id'], dict(observations=[]))['draft'] = text.get('1.0', 'end-1c')
            save_json(path, notes)

    def describe(*_):
        case = cases[listing.curselection()[0]]
        description.set(case['steps']+'\n\nExpected: '+case['expected'])

    def perform(action, done):
        if busy[0]:
            return
        busy[0] = True
        def worker():
            try:
                events.put((done, action(), None))
            except Exception as error:
                events.put((done, None, error))
        threading.Thread(target=worker, daemon=True).start()

    def poll():
        try:
            done, result, error = events.get_nowait()
            busy[0] = False
            if error:
                status.set(str(error))
                messagebox.showerror('Review setup', str(error))
            else:
                done(result)
        except queue.Empty:
            pass
        window.after(50, poll)

    def load():
        if busy[0]:
            return
        draft()
        case = cases[listing.curselection()[0]]
        status.set('Preparing '+case['title']+'. Complete the launcher if it is shown.')
        def ready(evidence):
            active[0] = case
            text.delete('1.0', 'end')
            row = notes['scenarios'].get(case['id'], {})
            text.insert('1.0', row.get('draft', ''))
            previous = row.get('observations', [])
            history.set('Not reviewed.' if not previous else 'Latest: '+previous[-1]['status']+'; earlier observations retained.')
            status.set('Paused and ready. Check the scene, then press Play. Normal audio is enabled.')
            save_json(game.root/'current-session.json', dict(case=case['id'], at=stamp(), **evidence))
        perform(lambda: game.start(case), ready)

    def record(verdict):
        if not active[0] or busy[0]:
            return
        if cases[listing.curselection()[0]]['id'] != active[0]['id']:
            status.set('Load the selected case before recording its result.')
            return
        draft()
        case = active[0]
        note = text.get('1.0', 'end-1c')
        def collect():
            game.pause()
            return game.capture('observation')
        def saved(evidence):
            row = notes['scenarios'].setdefault(case['id'], dict(observations=[]))
            row['observations'].append(dict(at=stamp(), status=verdict, note=note, **evidence))
            save_json(path, notes)
            history.set('Latest: '+verdict+'; earlier observations retained.')
            status.set('Saved '+verdict+'. The game is paused.')
        perform(collect, saved)

    ttk.Button(controls, text='Load selected / Restart', command=load).pack(side='left', padx=3)
    ttk.Button(controls, text='Play', command=lambda: perform(game.play, lambda _: status.set('Playing.'))).pack(side='left', padx=3)
    ttk.Button(controls, text='Pause', command=lambda: perform(game.pause, lambda _: status.set('Paused.'))).pack(side='left', padx=3)
    for value in ('Pass', 'Bug found', 'Deferred'):
        ttk.Button(verdicts, text=value, command=lambda v=value: record(v)).pack(side='left', padx=3)
    def close():
        if busy[0]:
            status.set('Wait for the current runtime request before closing.')
            return
        draft()
        perform(game.close, lambda _: window.destroy())
    window.protocol('WM_DELETE_WINDOW', close)
    listing.bind('<<ListboxSelect>>', describe)
    describe()
    poll()
    window.mainloop()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--manifest', type=Path, required=True)
    run_ui(parser.parse_args().manifest.resolve())
