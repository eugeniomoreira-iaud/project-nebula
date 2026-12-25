"""Pair every disc of the symbol with one dot of the version spiral (same formula as spiral() in Film.tsx).

Run from docs/design/video with its .venv, after prepare.py: python ../../../video/nebula-reels/pair.py
"""
import json
from pathlib import Path
import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.spatial.distance import cdist

f = Path(__file__).parent / "public/data.json"
d = json.loads(f.read_text())
MAJOR, MINOR = [174, 420, 719, 725, 756, 803], [178, 806, 809, 815, 819, 821, 830, 845]
N, SIZE, TURN = 845, 620, 1.5 * np.pi
i = np.arange(1, N + 1)
a = i * np.pi * (3 - np.sqrt(5))
p = np.c_[np.cos(a), np.sin(a)] * (16.6 * np.sqrt(i - .4))[:, None]
dots = np.array(d["dots"])
# 58 discs more than dots: the versions split
own = np.r_[i, np.repeat(MAJOR, 8), MINOR, MINOR[:len(dots) - N - 56]]
b = (dots[:, :2] / 100 - .5) * SIZE
c, s = np.cos(-TURN), np.sin(-TURN)
b = b @ np.array([[c, s], [-s, c]])
r, k = linear_sum_assignment(cdist(p[own - 1] * .8, b) ** 1.6)
pair = np.empty(len(dots), int); pair[k] = own[r]
assert len(set(pair)) == N
d["pair"] = pair.tolist()
f.write_text(json.dumps(d))
print(len(pair))
