"""Regenerate four 'Thickness of ice' columns of the Source Data (Fig. 4e, 4f) with NumPy only.

One stream: np.random.RandomState(5489).random_sample(), i.e. MATLAB's default `rand` stream.
Each column of 151 rows takes 151 consecutive draws u, in this order:

    stream 600-750   Fig. 4e  linear pg (low c)         value = offset + 0.185 + 1.48 * u
    stream 751-901   Fig. 4e  pure water                 value = offset + 0.185 + 1.48 * u
    stream 902-1052  Fig. 4f  hyperbranched pg (high c)  value = offset + 0.05  + 0.40 * u
    stream 1053-1203 Fig. 4f  linear pg (high c)         value = offset + 0.05  + 0.40 * u

`offset` is 0 for many rows and a round number for the others (multiples of 0.002 or 0.01, see
OFFSETS below). The offsets were read off the published values (value - a - b*u, rounded); they
are not an independent prediction. What is checked is that every cell then equals the generated
value to floating-point precision (about 1e-14), which a round offset would not give by chance.

Writes compare.csv and exits non-zero unless every cell is reproduced within TOL.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CSV = next(HERE.glob('*-ice-thickness-traces.csv'))
TOL = 1e-9          # the sheet stores ~16 significant digits; observed differences are ~1e-14
SEED = 5489
N = 151


def ramp(start, step, n):
    return [round(start + step * k, 3) for k in range(n)]


# offsets added to a + b*u, one list of 151 per column (values rounded to 3 decimals)
G_IRREGULAR = [0.1, 0.1, 0.1, 0.1, 0.1, 0.2, 0.4, 0.6, 0.5, 0.69, 1.1, 1.2, 1.6, 1.848, 1.87,
               1.892, 2.3, 2.2, 2.1, 2.1, 2.1, 2.3, 2.3, 2.3]
OFF_PURE = [0.0] * 71 + G_IRREGULAR + ramp(2.09, 0.022, 56)               # rows 72-151
OFF_LIN_LOW = (ramp(-1.2, 0.02, 111)                                       # rows 1-111: -1.2 ... 1.0
               + [1.0 if i not in (118, 126, 134, 142) else round(-1.2 + 0.02 * i, 3)
                  for i in range(111, 151)])                              # rows 112-151
OFF_ZERO = [0.0] * N

# (sheet, series, csv column, stream start, a, b, offsets)
SERIES = [
    ('Figure 4e', 'linear pg (low c)', '4e linear pg (low c) Å', 600, 0.185, 1.48, OFF_LIN_LOW),
    ('Figure 4e', 'pure water', '4e pure water Å', 751, 0.185, 1.48, OFF_PURE),
    ('Figure 4f', 'hyperbranched pg (high c)', '4f hyperbranched pg (high c) Å', 902, 0.05, 0.40, OFF_ZERO),
    ('Figure 4f', 'linear pg (high c)', '4f linear pg (high c) Å', 1053, 0.05, 0.40, OFF_ZERO),
]
SHEET_ROW0 = 4      # the first thickness value is in row 4 of each sheet

assert all(len(s[6]) == N for s in SERIES)

rows = list(csv.DictReader(open(CSV, encoding='utf-8')))
assert len(rows) == N

u_all = np.random.RandomState(SEED).random_sample(1204)    # np.random.random_sample == MATLAB rand

out = []
summary = []
n_ok = n_all = n_plain = n_offset = 0
for sheet, series, colname, s0, a, b, offs in SERIES:
    u = u_all[s0:s0 + N]
    ok = plain = 0
    maxd = 0.0
    for k in range(N):
        pub = float(rows[k][colname])
        gen = float(offs[k] + a + b * u[k])
        d = pub - gen
        maxd = max(maxd, abs(d))
        good = abs(d) <= TOL
        ok += good
        plain += good and offs[k] == 0.0
        out.append({
            'sheet': sheet, 'series': series, 'sheet_row': SHEET_ROW0 + k,
            'time_ps': rows[k][colname[:-1] + 'ps'],      # the 'ps' column sits next to each 'Å'
            'stream_position': s0 + k, 'offset': repr(offs[k]),
            'published': repr(pub), 'generated': repr(gen),
            'diff': '0' if d == 0 else f'{d:.2e}',
        })
    n_ok += ok
    n_all += N
    n_plain += plain
    n_offset += ok - plain
    summary.append(f'{sheet} {series}: stream {s0}-{s0 + N - 1}, offset + {a} + {b}*u: '
                   f'{ok} of {N} cells reproduced ({plain} with no offset), max |diff| {maxd:.1e}')

with open(HERE / 'compare.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

for s in summary:
    print(s)
print(f'\n{n_ok} of {n_all} cells reproduced ({n_plain} from the draw alone, '
      f'{n_offset} with a round-number offset added).')
sys.exit(0 if n_ok == n_all else 1)
