#!/usr/bin/env python3
"""Clean build and sequential inherited regressions; optional full Lab 3 grade."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import time
from datetime import datetime
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pgtbl', action='store_true',
                        help='also require all Page Table features to pass')
    parser.add_argument('--full', action='store_true',
                        help='also run both feature edge suites, leaf analysis and xv6 quick tests')
    args = parser.parse_args()
    output = ROOT / 'artifacts/verification'
    output.mkdir(parents=True, exist_ok=True)
    context = {
        'commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT,
                                          text=True).strip(),
        'working_tree_status': subprocess.check_output(
            ['git', 'status', '--porcelain'], cwd=ROOT, text=True).splitlines(),
        'runs': [],
        'date': datetime.now(ZoneInfo('Asia/Bangkok')).isoformat(),
        'environment': {},
    }
    for name, command in [('gcc', ['riscv64-linux-gnu-gcc', '--version']),
                          ('qemu', ['qemu-system-riscv64', '--version']),
                          ('python', ['python3', '--version'])]:
        context['environment'][name] = subprocess.check_output(command, text=True).splitlines()[0]
    tracked = subprocess.check_output(['git', 'ls-files'], cwd=ROOT, text=True).splitlines()
    sources = [p for p in tracked if p.startswith(('kernel/', 'user/', 'tests/', 'mkfs/', 'conf/'))
               or p.startswith('grade-') or p in ('Makefile', 'gradelib.py',
                   'tools/verify-lab03.py', 'tools/analyze-vmprint.py', '.github/workflows/ci.yml')]
    context['source_sha256'] = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in sources}
    for path, digest in context['source_sha256'].items():
        committed = subprocess.check_output(['git', 'show', context['commit'] + ':' + path], cwd=ROOT)
        if hashlib.sha256(committed).hexdigest() != digest:
            raise SystemExit('Commit runtime changes before verification: ' + path)
    commands = [('clean', ['make', 'clean']),
                ('build', ['make', '-j4', 'kernel/kernel', 'fs.img']),
                ('lab01', ['make', 'check-lab01']),
                ('trace', ['make', 'check-trace']),
                ('lab02', ['make', 'check-lab02'])]
    if args.pgtbl or args.full:
        commands.append(('pgtbl', ['make', 'grade']))
    if args.full:
        commands += [
            ('leaf-analysis', ['python3', 'tools/analyze-vmprint.py', 'artifacts/lab3/vmprint.txt',
                               '--require-usyscall', '--output', 'artifacts/lab3/leaf-analysis.json',
                               '--markdown', 'artifacts/lab3/leaf-analysis.md']),
            ('ugetpid', ['make', 'check-ugetpid']),
            ('pgaccess', ['make', 'check-pgaccess']),
            ('kernel-quick', ['./grade-lab02-kernel']),
        ]
    for name, command in commands:
        print('$ ' + ' '.join(command), flush=True)
        started = time.monotonic()
        with (output / (name + '.txt')).open('w') as log:
            result = subprocess.run(command, cwd=ROOT, stdout=log,
                                    stderr=subprocess.STDOUT)
        context['runs'].append({'command': command, 'returncode': result.returncode,
                                'log': name + '.txt',
                                'elapsed_seconds': round(time.monotonic() - started, 2)})
        (output / 'context.json').write_text(
            json.dumps(context, ensure_ascii=False, indent=2) + '\n')
        print(f'  exit={result.returncode}; artifacts/verification/{name}.txt', flush=True)
        if result.returncode:
            raise SystemExit(result.returncode)
    for path, digest in context['source_sha256'].items():
        if hashlib.sha256((ROOT / path).read_bytes()).hexdigest() != digest:
            raise SystemExit('Runtime source changed during verification: ' + path)


if __name__ == '__main__':
    main()
