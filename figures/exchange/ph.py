import os
from pathlib import Path
import numpy as np, sys, subprocess
from multiprocessing import Pool


def field(f):
    s = f.read_text().split("internalField")[1].split(";")[0]
    return (
        np.fromstring(s.split("(")[1].split(")")[0], sep=" ")
        if "(" in s
        else float(s.split()[-1])
    )


def rank(args):
    i, t = args
    r = Path(os.environ["KELVIN_CASE"]) / f"processor{i}"
    d = r / str(t)
    ids = np.fromstring(
        (r / "constant/polyMesh/cellProcAddressing")
        .read_text()
        .split("\n(\n")[1]
        .split(")")[0],
        dtype=int,
        sep=" ",
    )
    x = ids % 200
    out = subprocess.check_output(
        ["grep", "-E", "^ +(-pH |SOLUTION_RAW )", str(d / "phreeqc.dmp")],
        env={"LC_ALL": "C", "PATH": "/usr/bin:/bin"},
    )
    raw = out.splitlines()
    assert len(raw) == 500000 and all(
        int(b.split()[1]) == j for j, b in enumerate(raw[::2])
    )
    ph = np.array([float(b.split()[1]) for b in raw[1::2]])
    h, oh, mn, mg, st, wk, bg = [
        field(d / f)
        for f in ("H+", "OH-", "Mn+2", "Mg+2", "Surf_sOMn+", "Surf_wOMn+", "Surf_wOMg+")
    ]
    area = field(r / "0/aSurf")
    eps = field(r / "0/eps")
    loss = field(r / "0/Surf_wOMg+") - bg

    def bins(a):
        return np.bincount(x, weights=a, minlength=200)

    a = np.array(
        [
            bins(z)
            for z in (
                eps,
                area,
                eps * ph,
                eps * h,
                eps * oh,
                eps * mn,
                eps * mg,
                area * ph,
                area * st,
                area * wk,
                area * loss,
                area * (loss > 0),
            )
        ]
    )
    return a, np.array([[z.min(), z.max()] for z in (ph, h, oh, mn, mg, st, wk, loss)])


with Pool(6) as pool:
    for t in map(int, sys.argv[1:]):
        a, b = zip(*pool.map(rank, [(i, t) for i in range(32)]))
        a = sum(a)
        v = np.stack([np.min(b, axis=0)[:, 0], np.max(b, axis=0)[:, 1]], axis=1)
        p = a[2:7] / a[0]
        s = a[7:] / a[1]
        np.savez(f"kelvin_{t}.npz", p=p, s=s, bounds=v, w=a[:2])
        print(
            t,
            "bounds",
            v,
            "min ph at",
            p[0].argmin(),
            p[0].min(),
            "area means",
            np.average(s, weights=a[1], axis=1),
            flush=True,
        )
