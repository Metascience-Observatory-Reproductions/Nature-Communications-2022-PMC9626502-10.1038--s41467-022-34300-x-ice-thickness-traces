"""Consistency checks on the transcribed Source Data (Fig. 4e, 4f). No random-number generator is used."""
import csv
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(next(HERE.glob('*-ice-thickness-traces.csv')), encoding='utf-8')))
C = lambda name: np.array([float(r[name]) for r in rows])

print('1. Time axes')
k = np.arange(151)
for p in ('4e', '4f'):
    print(f'   {p} ns column: max |ns - (70 + 0.4 k)| = {np.abs(C(p + " ns") - (70 + 0.4 * k)).max():.1e} (k = 0..150, 70 to 130 ns)')
for name in [c for c in rows[0] if c.endswith(' ps')]:
    print(f'   {name}: equals 70000 + 400 k ps: {bool(np.all(C(name) == 70000 + 400 * k))}')

ang = {'4e pure water': '4e pure water Å', '4e linear pg (low c)': '4e linear pg (low c) Å',
       '4e hyperbranched pg (low c)': '4e hyperbranched pg (low c) Å',
       '4f linear pg (high c)': '4f linear pg (high c) Å', '4f hyperbranched pg (high c)': '4f hyperbranched pg (high c) Å'}

print('\n2. Spread of the thickness columns (Å); a uniform band [lo, hi) has mean (lo+hi)/2 and SD (hi-lo)/sqrt(12)')
for label, name, sl, lo, hi in [('4f hyperbranched pg (high c), rows 1-151', ang['4f hyperbranched pg (high c)'], slice(0, 151), 0.05, 0.45),
                                ('4f linear pg (high c), rows 1-151', ang['4f linear pg (high c)'], slice(0, 151), 0.05, 0.45),
                                ('4e pure water, rows 1-71', ang['4e pure water'], slice(0, 71), 0.185, 1.665)]:
    v = C(name)[sl]
    print(f'   {label}: min {v.min():.4f}, max {v.max():.4f}, mean {v.mean():.4f} (uniform {((lo + hi) / 2):.4f}), '
          f'SD {v.std(ddof=1):.4f} (uniform {((hi - lo) / 12 ** 0.5):.4f}), n outside [{lo}, {hi}) = {int(((v < lo) | (v >= hi)).sum())}')

print('\n3. Trend: mean thickness (Å) in 10-row blocks (rows 1-10, 11-20, ..., 141-150)')
for label, name in ang.items():
    v = C(name)
    print(f'   {label:30s}', ' '.join(f'{v[i:i + 10].mean():6.2f}' for i in range(0, 150, 10)))

print('\n4. Statements in the text compared with the columns (130 ns is the last row)')
print(f'   "[linPG] grew to 0.19 nm in 130 ns": linear pg (low c) at 130 ns = {C(ang["4e linear pg (low c)"])[-1]:.3f} Å = {C(ang["4e linear pg (low c)"])[-1] / 10:.3f} nm')
print(f'   hbPG (low c) at 130 ns = {C(ang["4e hyperbranched pg (low c)"])[-1]:.3f} Å; pure water = {C(ang["4e pure water"])[-1]:.3f} Å; first hbPG (low c) value = {C(ang["4e hyperbranched pg (low c)"])[0]:g}')
print(f'   "number of H-bonds of hbPG with ice increased to 15": max of 4e hbPG column = {C("4e # of H-bond with ice: hbPG").max():g}')
for lab in ('hbPG', 'linPG'):
    v = C(f'4f # of H-bond with ice: {lab}')
    print(f'   "approximately 22 H-bonds per polymer" (4f): column {lab} mean {v.mean():.2f}, min {v.min():g}, max {v.max():g}')

print('\n5. Digits stored')
for label, name in ang.items():
    txt = [r[name] for r in rows]
    n17 = sum(len(t.replace('-', '').replace('.', '').lstrip('0')) >= 14 for t in txt)
    print(f'   {label:30s} {n17} of 151 cells have >= 14 significant digits (floating-point values, not rounded)')
