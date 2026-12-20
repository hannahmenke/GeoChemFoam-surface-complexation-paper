import numpy as np, sys, json, re
from pathlib import Path
from multiprocessing import Pool

paper = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(paper / "figures/scripts"))
from openfoam_field_io import read_internal_scalar as field

case = Path(sys.argv[1])
times = np.arange(0, 121, 20)


def one(i):
    r = case / f"processor{i}"
    ids = np.fromstring(
        (r / "constant/polyMesh/cellProcAddressing")
        .read_text()
        .split("\n(\n")[1]
        .split(")")[0],
        dtype=int,
        sep=" ",
    )
    assert len(ids) == 125**3
    x = ids % 500
    w = field(r / "0/eps")

    def avg(c):
        return np.bincount(x, weights=w * c, minlength=500)

    return np.array(
        [avg(1)] + [avg(field(r / str(t) / f)) for t in times for f in ["Sr+2", "Ca+2"]]
    )


with Pool(8) as p:
    a = sum(p.map(one, range(64)))
ref = json.loads((paper / "figures/png/fig08_estaillades_temporal.json").read_text())[
    "samples"
]
v = a[1:].reshape(7, 2, 500) / a[0] / np.array([1e-4, 1e-3])[:, None]
np.savez("profiles.npz", v=v, w=a[0])
for t, p, d in zip(times, v, ref):
    m = np.average(p, axis=1, weights=a[0])
    print(t, m, [d["sr_over_c_in"], d["ca_over_c_init"]], flush=True)
    np.testing.assert_allclose(m, [d["sr_over_c_in"], d["ca_over_c_init"]], atol=1e-10)
