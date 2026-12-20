#!/usr/bin/env python3
"""Audit the paper's figure, case, renderer, and external-asset map."""

from __future__ import annotations

import ast
import hashlib
import json
import re
import stat
import subprocess
import sys
from pathlib import Path


PAPER_ROOT = Path(__file__).resolve().parent
REPO_ROOT = PAPER_ROOT
MANIFEST = PAPER_ROOT / "reproducibility_manifest.json"
HEX40 = re.compile(r"[0-9a-f]{40}")
HEX64 = re.compile(r"[0-9a-f]{64}")
GRAPHICS = re.compile(r"\\includegraphics(?:\[[^]]*\])?\{([^}]+)\}")
INPUT = re.compile(r"\\input\{([^}]+)\}")
FIGURE_ENV = re.compile(
    r"\\begin\{figure\*?\}(.*?)\\end\{figure\*?\}", re.DOTALL
)


def fail(message: str, failures: list[str]) -> None:
    failures.append(message)


def repo_relative(path: Path) -> str:
    return path.resolve().relative_to(REPO_ROOT).as_posix()


def tracked_paths() -> set[str]:
    output = subprocess.check_output(
        ["git", "ls-files", "-z"], cwd=REPO_ROOT
    ).decode()
    return set(output.rstrip("\0").split("\0")) if output else set()


def local_path(relative: str) -> Path:
    path = (PAPER_ROOT / relative).resolve(strict=False)
    path.relative_to(REPO_ROOT)
    return path


def require_local(relative: str, label: str, tracked: set[str], failures: list[str]) -> Path:
    try:
        path = local_path(relative)
    except ValueError:
        fail(f"{label} escapes the repository: {relative}", failures)
        return PAPER_ROOT
    if not path.exists():
        fail(f"missing {label}: {relative}", failures)
    elif repo_relative(path) not in tracked and not path.is_dir():
        fail(f"untracked {label}: {relative}", failures)
    return path


def check_entrypoint(path: Path, label: str, failures: list[str]) -> None:
    if not path.is_file():
        return
    if path.suffix == ".sh":
        if not path.stat().st_mode & stat.S_IXUSR:
            fail(f"non-executable {label}: {repo_relative(path)}", failures)
        result = subprocess.run(["bash", "-n", path], capture_output=True, text=True)
        if result.returncode:
            fail(f"invalid shell syntax in {label}: {repo_relative(path)}", failures)
    elif path.suffix == ".py":
        try:
            ast.parse(path.read_text(), filename=str(path))
        except SyntaxError as error:
            fail(f"invalid Python syntax in {label}: {error}", failures)


def discovered_cases() -> set[str]:
    paths = {
        repo_relative(path)
        for path in (PAPER_ROOT / "cases").iterdir()
        if path.is_dir() and not path.name.startswith((".", "__"))
    }
    tutorial_root = REPO_ROOT / "tutorials/reactiveTransport"
    dbs_root = tutorial_root / "reactiveTransportDBSFoam"
    paths.update(
        repo_relative(path)
        for path in dbs_root.iterdir()
        if path.is_dir() and not path.name.startswith((".", "__"))
    )
    comparison = tutorial_root / "HM12SurfaceComplexationSolverComparison"
    paths.add(repo_relative(comparison))
    resolved = comparison / "resolved-snappy"
    if resolved.is_dir():
        paths.add(repo_relative(resolved))
    return paths


def check_tutorial_scope(failures: list[str]) -> None:
    tutorial_root = REPO_ROOT / "tutorials"
    unexpected = sorted(
        path.name
        for path in tutorial_root.iterdir()
        if path.is_dir() and path.name != "reactiveTransport"
    )
    if unexpected:
        fail(
            "tutorial trees outside the paper's reactive-transport scope: "
            f"{unexpected}",
            failures,
        )


def check_no_tracked_case_results(tracked: set[str], failures: list[str]) -> None:
    case_prefixes = (
        "cases/",
        "tutorials/reactiveTransport/",
    )
    forbidden: list[str] = []
    for relative in tracked:
        if not relative.startswith(case_prefixes):
            continue
        parts = Path(relative).parts
        name = parts[-1]
        if (
            "results" in parts
            or "postProcessing" in parts
            or any(re.fullmatch(r"processor\d+", part) for part in parts)
            or any(re.fullmatch(r"(?!0(?:\.0*)?$)\d+(?:\.\d+)?", part) for part in parts)
            or name.endswith((".out", ".log", ".pid", ".status"))
            or name in {"error.inp", "poroPerm.csv", "surface_area.json"}
        ):
            forbidden.append(relative)
    if forbidden:
        fail(f"tracked case results are forbidden: {sorted(forbidden)}", failures)


def document_figure_sequence(document: str, failures: list[str]) -> list[str | None]:
    """Return graphics in LaTeX figure order; ``None`` denotes a placeholder."""
    main_text = local_path(document).read_text()
    expanded: list[str] = []
    position = 0
    for match in INPUT.finditer(main_text):
        expanded.append(main_text[position : match.start()])
        source = local_path(match.group(1))
        if source.suffix == "":
            source = source.with_suffix(".tex")
        if not source.is_file():
            fail(f"missing {document} input: {match.group(1)}", failures)
            expanded.append(match.group(0))
        else:
            expanded.append(source.read_text())
        position = match.end()
    expanded.append(main_text[position:])

    sequence: list[str | None] = []
    for index, environment in enumerate(FIGURE_ENV.findall("".join(expanded)), 1):
        graphics = GRAPHICS.findall(environment)
        if len(graphics) > 1:
            fail(f"{document} Figure {index} contains multiple graphics", failures)
        sequence.append(graphics[0] if graphics else None)
    return sequence


def check_figure_map(
    figures: list[dict], document: str, label: str, case_ids: set[str],
    asset_ids: set[str], tracked: set[str], failures: list[str],
) -> tuple[set[str], list[str | None], dict[str, set[int]]]:
    """Check each document independently against its declared figures."""
    path = require_local(document, f"{label} document", tracked, failures)
    sequence = document_figure_sequence(document, failures) if path.is_file() else []
    numbers: set[int] = set()
    outputs: set[str] = set()
    figures_by_case = {case_id: set() for case_id in case_ids}
    for figure in figures:
        number = figure.get("number")
        valid_number = type(number) is int and number > 0
        if not valid_number or number in numbers:
            fail(f"invalid or duplicate {label} figure number: {number!r}", failures)
        else:
            numbers.add(number)
        name = f"{label} Figure {number}"
        placeholder = figure.get("placeholder", False)
        if not isinstance(placeholder, bool):
            fail(f"{name} placeholder flag is not boolean", failures)
        output = figure.get("output")
        if placeholder:
            if output is not None:
                fail(f"placeholder {name} must not declare an output", failures)
        elif not isinstance(output, str) or not output:
            fail(f"{name} has no output", failures)
        else:
            if output in outputs:
                fail(f"duplicate {label} figure output: {output}", failures)
            outputs.add(output)
            require_local(output, f"{name} output", tracked, failures)
        for key in ("run", "render"):
            if key in figure:
                entrypoint = require_local(str(figure[key]), f"{name} {key}", tracked, failures)
                check_entrypoint(entrypoint, f"{name} {key}", failures)
        for run_path in figure.get("runs", []):
            entrypoint = require_local(str(run_path), f"{name} run", tracked, failures)
            check_entrypoint(entrypoint, f"{name} run", failures)
        for evidence in figure.get("evidence", []):
            require_local(str(evidence), f"{name} evidence", tracked, failures)
        for case_id in figure.get("case_ids", []):
            if case_id not in case_ids:
                fail(f"{name} refers to unknown case id {case_id}", failures)
            elif valid_number:
                figures_by_case[case_id].add(number)
        for asset_id in figure.get("external_asset_ids", []):
            if asset_id not in asset_ids:
                fail(f"{name} refers to unknown external asset {asset_id}", failures)
    expected_numbers = set(range(1, len(figures) + 1))
    if numbers != expected_numbers:
        fail(f"{label} figure manifest numbers are {sorted(numbers)}, "
             f"expected 1--{len(expected_numbers)}", failures)
    manifest_sequence = [
        None if figure.get("placeholder", False) else figure.get("output")
        for figure in figures
    ]
    if manifest_sequence != sequence:
        fail(f"{label} manifest figure order does not match the LaTeX "
             f"figure-environment order: manifest={manifest_sequence}, "
             f"document={sequence}", failures)
    actual_outputs = {output for output in sequence if output is not None}
    if outputs != actual_outputs:
        fail(f"{label}/manifest figure mismatch: "
             f"manifest-only={sorted(outputs - actual_outputs)}, "
             f"document-only={sorted(actual_outputs - outputs)}", failures)
    return outputs, sequence, figures_by_case


def main() -> int:
    failures: list[str] = []
    data = json.loads(MANIFEST.read_text())
    external_path = local_path(data["external_assets"])
    external = json.loads(external_path.read_text())
    tracked = tracked_paths()
    check_tutorial_scope(failures)
    check_no_tracked_case_results(tracked, failures)

    if repo_relative(MANIFEST) not in tracked:
        fail("reproducibility_manifest.json is not Git-tracked", failures)
    if repo_relative(external_path) not in tracked:
        fail("external_assets.json is not Git-tracked", failures)
    for name in ("fvSchemes", "fvSolution"):
        require_local(
            f"scripts/snappyHexMeshSystem/{name}",
            f"snappyHexMesh benchmark template {name}",
            tracked,
            failures,
        )

    asset_ids: set[str] = set()
    for asset in external.get("assets", []):
        asset_id = asset.get("id")
        if not isinstance(asset_id, str) or asset_id in asset_ids:
            fail(f"invalid or duplicate external asset id: {asset_id!r}", failures)
            continue
        asset_ids.add(asset_id)
        commit = asset.get("source_commit", "")
        digest = asset.get("sha256", "")
        url = asset.get("url", "")
        if not HEX40.fullmatch(str(commit)) or str(commit) not in str(url):
            fail(f"external asset {asset_id} is not pinned to its immutable commit", failures)
        if not HEX64.fullmatch(str(digest)):
            fail(f"external asset {asset_id} has an invalid SHA-256", failures)
        if not asset.get("crop_xyz") or not asset.get("source_shape_xyz"):
            fail(f"external asset {asset_id} lacks shape/crop metadata", failures)
        target = (REPO_ROOT / str(asset.get("target", ""))).absolute()
        try:
            relative_target = target.relative_to(REPO_ROOT).as_posix()
        except ValueError:
            fail(f"external asset target escapes repository: {asset_id}", failures)
        else:
            if relative_target in tracked:
                fail(f"external asset is duplicated in Git: {relative_target}", failures)

    case_ids = {case["id"] for case in data.get("cases", [])}
    outputs, manuscript_sequence, figures_by_case = check_figure_map(
        data.get("figures", []), data["paper"], "manuscript", case_ids,
        asset_ids, tracked, failures,
    )
    supplementary_outputs, supplementary_sequence, supplementary_by_case = check_figure_map(
        data.get("supplementary_figures", []), data["supporting_information"],
        "supplementary", case_ids, asset_ids, tracked, failures,
    )

    archived_outputs: set[str] = set()
    for figure in data.get("archived_figure_assets", []):
        output = str(figure["output"])
        archived_outputs.add(output)
        commit = figure["source_paper_commit"]
        if not HEX40.fullmatch(commit) or not HEX64.fullmatch(figure["sha256"]):
            fail(f"invalid archived figure reference: {output}", failures)
        elif figure["superseded_by"] not in outputs | supplementary_outputs:
            fail(f"missing replacement for {output}", failures)
        elif subprocess.run(["git", "cat-file", "-e", commit], cwd=REPO_ROOT,
                            stderr=subprocess.DEVNULL).returncode == 0:
            blob = subprocess.run(["git", "show", f"{commit}:{output}"],
                                  cwd=REPO_ROOT, stdout=subprocess.PIPE)
            if blob.returncode or hashlib.sha256(blob.stdout).hexdigest() != figure["sha256"]:
                fail(f"archived figure checksum mismatch: {output}", failures)
        elif subprocess.check_output(["git", "rev-parse", "--is-shallow-repository"],
                                     cwd=REPO_ROOT).strip() != b"true":
            fail(f"missing archived figure commit: {commit}", failures)
        else:
            print(f"Shallow checkout: skipped historical image verification for {output}")
        renderer = require_local(str(figure["render"]), "archived figure renderer", tracked, failures)
        check_entrypoint(renderer, "archived figure renderer", failures)
        for evidence in figure.get("evidence", []):
            require_local(str(evidence), "archived figure evidence", tracked, failures)
    png_outputs = {
        path.relative_to(PAPER_ROOT).as_posix()
        for path in (PAPER_ROOT / "figures/png").glob("*.png")
    }
    documented_outputs = outputs | supplementary_outputs
    if archived_outputs & (outputs | supplementary_outputs):
        fail("archived figure assets overlap current document figures", failures)
    if png_outputs != documented_outputs:
        fail(
            "undocumented/orphan PNG mismatch: "
            f"undocumented={sorted(png_outputs - documented_outputs)}, "
            f"missing={sorted(documented_outputs - png_outputs)}",
            failures,
        )

    declared_case_paths: set[str] = set()
    for case in data.get("cases", []):
        path = require_local(str(case["path"]), f"case {case['id']}", tracked, failures)
        declared_case_paths.add(repo_relative(path))
        if not case.get("classification"):
            fail(f"case {case['id']} has no classification", failures)
        declared_figures = case.get("figures", [])
        if (
            not isinstance(declared_figures, list)
            or any(not isinstance(number, int) for number in declared_figures)
            or declared_figures != sorted(set(declared_figures))
        ):
            fail(f"case {case['id']} has an invalid figure list", failures)
        elif set(declared_figures) != figures_by_case[case["id"]]:
            fail(
                f"case {case['id']} reverse figure map is {declared_figures}, "
                f"expected {sorted(figures_by_case[case['id']])}",
                failures,
            )
        declared_supplementary = case.get("supplementary_figures", [])
        if (
            not isinstance(declared_supplementary, list)
            or any(type(number) is not int for number in declared_supplementary)
            or declared_supplementary != sorted(set(declared_supplementary))
        ):
            fail(f"case {case['id']} has an invalid supplementary figure list", failures)
        elif set(declared_supplementary) != supplementary_by_case[case["id"]]:
            fail(
                f"case {case['id']} reverse supplementary figure map is "
                f"{declared_supplementary}, expected "
                f"{sorted(supplementary_by_case[case['id']])}", failures,
            )
    found_cases = discovered_cases()
    if found_cases != declared_case_paths:
        fail(
            "case inventory mismatch: "
            f"unclassified={sorted(found_cases - declared_case_paths)}, "
            f"missing={sorted(declared_case_paths - found_cases)}",
            failures,
        )

    if failures:
        print("Reproducibility audit FAILED:", file=sys.stderr)
        for message in failures:
            print(f"- {message}", file=sys.stderr)
        return 1
    print(
        f"Reproducibility audit passed: {len(manuscript_sequence)} manuscript figure "
        f"environments ({len(outputs)} raster-backed, "
        f"{manuscript_sequence.count(None)} placeholder), "
        f"{len(supplementary_sequence)} supplementary figures, "
        f"{len(archived_outputs)} archived figure assets, {len(declared_case_paths)} cases, "
        f"and {len(asset_ids)} external assets are fully classified."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
