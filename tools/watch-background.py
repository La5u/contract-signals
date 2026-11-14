#!/usr/bin/python3
"""Observe existing project workers; never replay agents or bypass API quotas."""
import datetime
import json
import os
from pathlib import Path
import shutil
import subprocess
import time

ROOT = Path('/home/lasu/coding/contract-signals')
STATE = Path.home() / '.local/state/contract-signals'
STATE.mkdir(parents=True, exist_ok=True)
now = time.time()
processes = []
for proc in Path('/proc').iterdir():
    if not proc.name.isdigit():
        continue
    try:
        if proc.stat().st_uid != os.getuid() or proc.joinpath('cwd').resolve() != ROOT:
            continue
        comm = proc.joinpath('comm').read_text().strip()
        args = proc.joinpath('cmdline').read_bytes().replace(b'\0', b' ').decode(errors='replace')
        stat = proc.joinpath('stat').read_text().split(') ', 1)[1].split()[0]
        if stat == 'Z':
            continue
        if comm in ('pi', 'claude') or 'fetch-korea-opnstd-contracts.py' in args:
            processes.append({'pid': int(proc.name), 'kind': 'korea' if 'fetch-korea-opnstd-contracts.py' in args else 'coding', 'name': comm})
    except (OSError, ValueError):
        continue

def systemctl(*args):
    result = subprocess.run(['systemctl', '--user', *args], capture_output=True, text=True, timeout=15)
    return result.stdout.strip()

alerts = []
logs = {}
workers = [p for p in processes if p['kind'] == 'korea']
for label in 'EFGH':
    path = Path.home() / f'.cache/contract-signals/korea/opnstd-backfill-{label}.log'
    try:
        age = int(now - path.stat().st_mtime)
        with path.open('rb') as f:
            f.seek(max(0, path.stat().st_size - 2048))
            tail = f.read().decode(errors='replace').splitlines()[-4:]
        logs[label] = {'age_seconds': age, 'tail': tail}
        if workers and age > 1800 and not any('== exit ' in line for line in tail):
            alerts.append(f'Korea {label}: no log progress for {age // 60} minutes; inspect before restarting')
    except OSError as exc:
        alerts.append(f'Korea {label}: log unavailable: {exc}')
units = {}
for day in ('20261017', '20261018', '20261019'):
    unit = f'korea-backfill-{day}.service'
    units[unit] = systemctl('show', unit, '-p', 'ActiveState', '-p', 'SubState', '-p', 'Result')
    if 'ActiveState=failed' in units[unit]:
        alerts.append(f'{unit} failed; inspect quota and logs before restarting')
old_path = STATE / 'background-status.json'
try:
    old = json.loads(old_path.read_text())
except (OSError, ValueError):
    old = {}
if any(p['kind'] == 'coding' for p in old.get('processes', [])) and not any(p['kind'] == 'coding' for p in processes):
    alerts.append('Project coding processes have exited (may be normal completion); review their sessions')
report = {'checked_at': datetime.datetime.now().astimezone().isoformat(), 'mode': 'observe-and-alert; no automatic restarts', 'processes': processes, 'korea_logs': logs, 'units': units, 'timers': systemctl('list-timers', '--all', '--no-pager', 'korea-backfill-*'), 'alerts': alerts}
tmp = STATE / 'background-status.tmp'
tmp.write_text(json.dumps(report, indent=2) + '\n')
tmp.replace(old_path)
if alerts and alerts != old.get('alerts'):
    message = '\n'.join(alerts)
    print(message, flush=True)
    with (STATE / 'background-alerts.log').open('a') as f:
        f.write(report['checked_at'] + '\n' + message + '\n')
    if shutil.which('notify-send'):
        subprocess.run(['notify-send', 'Contract Signals background workers', message], timeout=10, check=False)
print(f"Checked: {sum(p['kind'] == 'coding' for p in processes)} coding processes, {len(workers)} Korea workers, {len(alerts)} alerts")
