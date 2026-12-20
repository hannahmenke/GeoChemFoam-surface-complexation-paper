import os
from pathlib import Path
from multiprocessing import Pool
import numpy as np, subprocess


def read(i):
    r = Path(os.environ["KELVIN_CASE"]) / f"processor{i}"
    ids = np.fromstring(
        (r / "constant/polyMesh/cellProcAddressing")
        .read_text()
        .split("\n(\n")[1]
        .split(")")[0],
        dtype=int,
        sep=" ",
    )
    a = subprocess.check_output(
        ["grep", "-E", "^ +(-pH |SOLUTION_RAW )", str(r / "6/phreeqc.dmp")],
        env={"LC_ALL": "C", "PATH": "/usr/bin:/bin"},
    ).splitlines()
    assert len(a) == 500000 and all(
        int(b.split()[1]) == j for j, b in enumerate(a[::2])
    )
    ph = np.array([float(b.split()[1]) for b in a[1::2]])
    assert np.all(np.isfinite(ph))
    return ids, ph


v = np.full(8000000, np.nan)
with Pool(6) as pool:
    for ids, p in pool.imap_unordered(read, range(32)):
        v[ids] = p
assert np.all(np.isfinite(v))
np.testing.assert_allclose([v.min(), v.max()], np.load("kelvin_6.npz")["bounds"][0])
print(v.min(), v.max())
np.save("activity_ph_6.npy", v.reshape((200,) * 3, order="F"))
