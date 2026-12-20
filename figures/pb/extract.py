"""Read the eight-rank Pb fracture case at the manuscript output times."""
from pathlib import Path
import re
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from generate_2d_raw_geometry import assemble_parallel_field, parse_scalar_field


def outlet_faces(rank):
    mesh = rank / "constant/polyMesh"
    patch = re.search(r"\boutlet\s*\{([^}]+)", (mesh / "boundary").read_text())[1]
    count = int(re.search(r"nFaces\s+(\d+)", patch)[1])
    if not count:
        return np.array([], dtype=int), np.array([])
    start = int(re.search(r"startFace\s+(\d+)", patch)[1])
    owners = re.search(r"\n\(\s*(.*?)\)", (mesh / "owner").read_text(), re.S)[1]
    cells = np.fromstring(owners, sep=" ", dtype=int)[start:start + count]
    patch = re.search(r"\boutlet\s*\{([^}]+)", (rank / "0/phi").read_text())[1]
    flux = np.fromstring(re.search(r"\((.*?)\)", patch, re.S)[1], sep=" ")
    if len(flux) != count or len(cells) != count or not np.all(flux > 0):
        raise ValueError(f"Unexpected outlet flux or addressing in {rank}")
    return cells, flux


def read_case(case):
    times = np.arange(0, 1001, 100)
    uptake = np.zeros((2, len(times)))
    outlet = np.zeros(len(times))
    flow = 0.
    for i in range(8):
        rank = case / f"processor{i}"
        area = parse_scalar_field(rank / "0/aSurf")
        cells, flux = outlet_faces(rank)
        flow += flux.sum()
        for j, t in enumerate(times):
            folder = rank / str(t)
            free = np.broadcast_to(parse_scalar_field(folder / "Pb+2"), area.shape)
            outlet[j] += flux @ free[cells]
            for k, name in enumerate(("Surf_sOPb+", "Surf_wOPb+")):
                # Cell volume 4e-12 m³ times 1e12 nmol/kmol.
                uptake[k, j] += 4 * np.sum(area * parse_scalar_field(folder / name))
    if flow <= 0:
        raise ValueError("No outlet flow")
    uptake -= uptake[:, :1].copy()
    fields = [assemble_parallel_field(case, t, name, 250, 250, 4, 2)
              for t, name in (("400", "Pb+2"), ("400", "Surf_sOPb+"), ("0", "aSurf"))]
    return fields, (times, outlet / (flow * 1e-3), *uptake)
