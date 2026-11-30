#!/usr/bin/env python3
"""Validate an init vmprint tree against its actual ELF and explain every leaf."""

import argparse
import json
from pathlib import Path
import re
import struct

PAGE = 4096
MAXVA = 1 << 38


def analyze(log, elf, stack_pages=2, require_usyscall=False):
    data = Path(elf).read_bytes()
    header = struct.unpack_from('<16sHHIQQQIHHHHHH', data)
    assert header[0][:5] == b'\x7fELF\x02' and header[0][5] == 1, 'Expected little-endian ELF64'
    expected = {}
    end = 0
    for i in range(header[10]):
        kind, flags, _, va, _, _, size, _ = struct.unpack_from(
            '<IIQQQQQQ', data, header[5] + i * header[9])
        if kind != 1 or size == 0:
            continue
        end = max(end, va + size)
        for page in range(va // PAGE * PAGE, (va + size + PAGE - 1) // PAGE * PAGE, PAGE):
            expected[page] = ('text/rodata' if flags & 1 else 'data/BSS',
                              1 | 2 | 16 | (8 if flags & 1 else 0) | (4 if flags & 2 else 0))
    guard = (end + PAGE - 1) // PAGE * PAGE
    expected[guard] = ('stack guard', 1 | 2 | 4)
    for i in range(stack_pages):
        expected[guard + (i + 1) * PAGE] = (f'user stack {i + 1}', 1 | 2 | 4 | 16)
    expected[MAXVA - PAGE] = ('TRAMPOLINE', 1 | 2 | 8)
    expected[MAXVA - 2 * PAGE] = ('TRAPFRAME', 1 | 2 | 4)

    text = Path(log).read_text()
    title = re.search(r'^page table (0x[0-9a-f]{16})$', text, re.M)
    assert title, 'Missing page table header'
    root = int(title[1], 16)
    assert root and root % PAGE == 0, 'Unaligned root table'
    block = text[title.end():].split('init: starting sh', 1)[0]
    pattern = re.compile(r'((?: \.\.){1,3})(\d+): pte (0x[0-9a-f]{16}) pa (0x[0-9a-f]{16})')
    parents, previous, paths, leaves = [], None, set(), {}
    entries = 0
    for line in block.splitlines():
        if not line.startswith(' ..'):
            continue
        row = pattern.fullmatch(line)
        assert row, f'Invalid PTE output line: {line}'
        indent, index, raw, physical = row.groups()
        depth, index, pte, pa = indent.count('..'), int(index), int(raw, 16), int(physical, 16)
        assert 0 <= index < 512 and pte & 1, 'Invalid entry printed'
        assert pa == (pte >> 10) << 12, 'PTE2PA mismatch'
        assert depth <= len(parents) + 1, 'Missing parent entry'
        parents = parents[:depth - 1]
        path = tuple(parents + [index])
        assert path not in paths and (previous is None or previous < path), 'Duplicate or unsorted traversal'
        paths.add(path)
        previous = path
        entries += 1
        if pte & 14:
            assert depth == 3, 'Expected 4 KiB leaf'
            va = sum(v << (30 - 9 * i) for i, v in enumerate(path))
            leaves[va] = {'path': list(path), 'va': f'0x{va:016x}', 'pa': physical,
                          'pte': raw, 'flags': ' '.join(name for bit, name in
                            [(1, 'V'), (2, 'R'), (4, 'W'), (8, 'X'), (16, 'U'), (64, 'A'), (128, 'D')]
                            if pte & bit)}
        else:
            assert depth < 3 and pte & 31 == 1, 'Invalid non-leaf'
            parents.append(index)
    usyscall = MAXVA - 3 * PAGE
    if require_usyscall or usyscall in leaves:
        expected[usyscall] = ('USYSCALL', 1 | 2 | 16)
    assert set(leaves) == set(expected), 'Leaf set differs from ELF, stack and special mappings'
    for va, (name, flags) in expected.items():
        assert int(leaves[va]['pte'], 16) & 31 == flags, f'Wrong permissions for {name}'
        leaves[va]['purpose'] = name
    assert len({row['pa'] for row in leaves.values()}) == len(leaves), 'Unexpected physical-page alias'
    return {'root': title[1], 'entries': entries, 'leaf_count': len(leaves),
            'stack_pages': stack_pages, 'leaves': [leaves[v] for v in sorted(leaves)]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('log')
    parser.add_argument('--elf', default='user/_init')
    parser.add_argument('--stack-pages', type=int, default=2)
    parser.add_argument('--require-usyscall', action='store_true')
    parser.add_argument('--output', required=True)
    parser.add_argument('--markdown')
    args = parser.parse_args()
    result = analyze(args.log, args.elf, args.stack_pages, args.require_usyscall)
    Path(args.output).write_text(json.dumps(result, indent=2) + '\n')
    if args.markdown:
        lines = ['| VA | PA | PTE | Flags | Nội dung |', '|---|---|---|---|---|']
        lines += [f"| `{p['va']}` | `{p['pa']}` | `{p['pte']}` | {p['flags']} | {p['purpose']} |"
                  for p in result['leaves']]
        Path(args.markdown).write_text('\n'.join(lines) + '\n')
    print(f"vmprint: {result['entries']} valid entries, {result['leaf_count']} leaves; ELF/layout/permissions PASS")


if __name__ == '__main__':
    main()
