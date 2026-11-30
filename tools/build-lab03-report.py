#!/usr/bin/env python3
"""Rebuild the Lab 3 report from committed-source verification evidence."""

import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
PDF_NAME = '24120293_24120347_24120468_Report.pdf'


def tex(value):
    replacements = {'\\': r'\textbackslash{}', '&': r'\&', '%': r'\%', '$': r'\$',
                    '#': r'\#', '_': r'\_', '{': r'\{', '}': r'\}'}
    return ''.join(replacements.get(c, c) for c in str(value))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tectonic', default=shutil.which('tectonic'))
    parser.add_argument('--prepare-only', action='store_true')
    args = parser.parse_args()
    evidence = ROOT / 'docs/lab03/validation'
    context = json.loads((evidence / 'context.json').read_text())
    assert len(context['runs']) == 10 and all(r['returncode'] == 0 for r in context['runs']), 'Full verification is required'
    for path, digest in context['source_sha256'].items():
        assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest, path
        content = subprocess.check_output(['git', 'show', context['commit'] + ':' + path], cwd=ROOT)
        assert hashlib.sha256(content).hexdigest() == digest, path
    for path, digest in json.loads((evidence / 'SHA256SUMS.json').read_text()).items():
        assert hashlib.sha256((evidence / path).read_bytes()).hexdigest() == digest, path
    leaf = json.loads((evidence / 'leaf-analysis.json').read_text())
    assert leaf['leaf_count'] == 8
    macro = {'SourceCommit': context['commit'][:7],
             'ValidationDate': datetime.fromisoformat(context['date']).strftime('%d/%m/%Y'),
             'EntryCount': leaf['entries'], 'LeafCount': leaf['leaf_count'],
             'PageTableRoot': leaf['root']}
    for key, name in [('gcc', 'GCCVersion'), ('qemu', 'QEMUVersion'), ('python', 'PythonVersion')]:
        macro[name] = re.search(r'\d+\.\d+\.\d+', context['environment'][key])[0]
    counts = {}
    for name in ['pgtbl', 'ugetpid', 'pgaccess', 'lab01', 'trace', 'lab02']:
        text = (evidence / (name + '.txt')).read_text()
        counts[name] = text.count(': OK')
        if name in ['pgtbl', 'ugetpid', 'pgaccess']:
            assert 'Score: 100/100' in text, name
    macro.update(GradeGroups=counts['pgtbl'], UgetpidGroups=counts['ugetpid'],
                 PgaccessGroups=counts['pgaccess'], RegressionGroups=sum(counts[k] for k in ['lab01', 'trace', 'lab02']))
    quick = (evidence / 'qemu-usertests.txt').read_text()
    assert 'ALL TESTS PASSED' in quick
    macro['KernelTests'] = len(re.findall(r'^test [^:\n]+:', quick, re.M))
    purposes = {'text/rodata': 'Mã lệnh và hằng', 'data/BSS': 'Dữ liệu và BSS',
                'stack guard': 'Guard: chặn user', 'user stack 1': 'User stack 1',
                'user stack 2': 'User stack 2', 'USYSCALL': 'PID của process (user chỉ đọc)',
                'TRAPFRAME': 'Thanh ghi chuyển user/kernel', 'TRAMPOLINE': 'Code chuyển bảng trang/trap'}
    rows = [r'\code{' + hex(int(p['va'], 16)) + '} & ' + tex(p['flags']) + ' & ' +
            tex(purposes[p['purpose']]) + r'\\' for p in leaf['leaves']]
    data = '\n'.join('\\newcommand{\\' + name + '}{' + tex(value) + '}' for name, value in macro.items())
    data += '\n' + r'\newcommand{\LeafRows}{' + '\n'.join(rows) + '}\n'
    (ROOT / 'docs/lab03/report-data.tex').write_text(data)
    boot = (evidence / 'vmprint.txt').read_text()
    header = re.search(r'^page table 0x[0-9a-f]{16}$', boot, re.M)
    lines = [header[0]] + [line for line in boot[header.end():].split('init: starting sh')[0].splitlines() if line.startswith(' ..')]
    (ROOT / 'docs/lab03/report-vmprint.txt').write_text('\n'.join(lines) + '\n')
    grade = (evidence / 'pgtbl.txt').read_text()
    summary = [line for line in grade.splitlines() if ': OK' in line or line.startswith('Score:')]
    (ROOT / 'docs/lab03/report-tests.txt').write_text('\n'.join(summary) + '\n')
    if args.prepare_only:
        return
    if not args.tectonic:
        raise SystemExit('Install Tectonic or pass --tectonic /path/to/tectonic')
    output = ROOT / 'artifacts/report-build'
    output.mkdir(parents=True, exist_ok=True)
    command = [str(Path(args.tectonic).resolve()), '--outdir', str(output), '--keep-logs', 'OS3Lab_Report.tex']
    with (output / 'build.txt').open('w') as log:
        subprocess.run(command, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT, check=True)
    shutil.copyfile(output / 'OS3Lab_Report.pdf', ROOT / PDF_NAME)
    print(ROOT / PDF_NAME)


if __name__ == '__main__':
    main()
