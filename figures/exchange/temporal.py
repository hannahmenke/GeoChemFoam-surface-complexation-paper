"""Extract Kelvin means with pore-volume and reactive-area weights."""

from pathlib import Path
import argparse, hashlib, sys
from multiprocessing import Pool
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from openfoam_field_io import read_internal_scalar


def partition(args):
    case, i, end = args
    r = case / f"processor{i}"
    hashes = []

    def field(t, name):
        path = r / str(t) / name
        hashes.append(
            hashlib.sha256(path.read_bytes()).hexdigest()
            + "  "
            + str(path.relative_to(case))
        )
        v = read_internal_scalar(path)
        assert np.isfinite(v).all()
        return v

    eps = field(0, "eps")
    area = field(0, "aSurf")
    rows = []
    for t in range(0, end + 1, 3):
        if t and not (r / str(t) / "phreeqc.complete").is_file():
            raise ValueError(f"Incomplete {r} at {t} s")
        for name, v in [
            ("Surf_s", 0.005 / 53300 / 1000),
            ("Surf_w", 0.2 / 53300 / 1000),
        ]:
            np.testing.assert_allclose(field(t, name), v, rtol=1e-12, atol=0)
        rows.append(
            [eps.sum(), area.sum()]
            + [
                np.sum(w * field(t, k))
                for k, w in [
                    ("Mn+2", eps),
                    ("Mg+2", eps),
                    ("Surf_sOMn+", area),
                    ("Surf_wOMn+", area),
                    ("Surf_wOMg+", area),
                ]
            ]
        )
    return np.array(rows), hashes


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("case", type=Path)
    p.add_argument("--end", type=int, default=48)
    a = p.parse_args()
    assert 0 < a.end <= 48 and a.end % 3 == 0
    with Pool(8) as pool:
        arrays, hashes = zip(
            *pool.map(partition, [(a.case, i, a.end) for i in range(32)])
        )
    s = sum(arrays)
    means = s[:, 2:] / s[:, [0, 0, 1, 1, 1]]
    np.savetxt(
        "kelvin_series.csv",
        np.column_stack([np.arange(0, a.end + 1, 3), means]),
        delimiter=",",
        header="time_s,Mn_mol_L,Mg_mol_L,strong_Mn_kmol_m2,weak_Mn_kmol_m2,weak_Mg_kmol_m2",
    )
    Path("fields.sha256").write_text(
        "".join(line + "\n" for group in hashes for line in group)
    )
