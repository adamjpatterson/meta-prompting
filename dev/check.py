#!/usr/bin/env python3
"""Run repository static checks using the isolated development environment."""

from pathlib import Path, PureWindowsPath
import subprocess
import sys
from urllib.parse import unquote, urlsplit
from urllib.request import url2pathname


ROOT = Path(__file__).resolve().parent.parent
VENDORED = ROOT / ".agents/skills/semantic-knowledge-graph-codex"
PACKAGES = [ROOT / "skills" / f"meta-prompting-{host}" for host in ("codex", "opencode", "claude")]


def local_link_error(source, destination, boundary=None):
    """Check file existence and package containment; fragments are not checked."""
    url = urlsplit(destination)
    if boundary is not None and not url.netloc and PureWindowsPath(unquote(destination)).is_absolute():
        return f"{source.relative_to(ROOT)}: absolute paths are not portable package links: {destination}"
    if url.scheme == "file":
        if boundary is not None:
            return f"{source.relative_to(ROOT)}: file URLs are not portable package links: {destination}"
        if url.netloc:
            return f"{source.relative_to(ROOT)}: nonlocal file URL: {destination}"
        target = Path(url2pathname(url.path))
        if not target.exists():
            return f"{source.relative_to(ROOT)}: missing link target: {destination}"
        return None
    if url.scheme or url.netloc:
        return None
    if boundary is not None and Path(unquote(url.path)).is_absolute():
        return f"{source.relative_to(ROOT)}: absolute paths are not portable package links: {destination}"
    target = (source.parent / unquote(url.path)).resolve() if url.path else source.resolve()
    if boundary is not None and not target.is_relative_to(boundary.resolve()):
        return f"{source.relative_to(ROOT)}: link escapes package: {destination}"
    if not target.exists():
        return f"{source.relative_to(ROOT)}: missing link target: {destination}"
    return None


def check_graph_catalog(graph_type, uri_type):
    """Check this repository's catalog coverage and definition dependencies."""
    namespace = "urn:meta-prompting:"
    def term(name):
        return uri_type(namespace + name)

    errors, graphs = [], {}
    paths = [ROOT / "KNOWLEDGE.ttl", *sorted((ROOT / ".knowledge").glob("*.ttl"))]
    for path in paths:
        try:
            graphs[path.resolve()] = graph_type().parse(path, format="turtle")
        except Exception as exc:
            errors.append(f"{path.relative_to(ROOT)}: {exc}")
    catalog = graphs.get((ROOT / "KNOWLEDGE.ttl").resolve())
    if catalog is None:
        return errors
    entries = set(catalog.objects(term("catalog"), term("module")))
    if not entries:
        errors.append("Catalog has no module entries")
    module_paths = {}
    for entry in sorted(entries, key=str):
        destinations = list(catalog.objects(entry, term("file")))
        if len(destinations) != 1:
            errors.append(f"{entry}: expected exactly one module file")
            continue
        url = urlsplit(str(destinations[0]))
        if not isinstance(destinations[0], uri_type) or url.scheme != "file" or url.netloc or url.fragment or url.query:
            errors.append(f"{entry}: expected a local module file IRI")
            continue
        path = Path(url2pathname(url.path)).resolve()
        if path.parent != (ROOT / ".knowledge").resolve() or path.suffix != ".ttl":
            errors.append(f"{entry}: module target must be a Turtle file in .knowledge/")
            continue
        if path in module_paths.values():
            errors.append(f"{entry}: module file is listed more than once: {path.name}")
        module_paths[entry] = path
        if path not in graphs:
            errors.append(f"{entry}: module file is missing or invalid: {path.name}")
    listed = set(module_paths.values())
    for path in paths[1:]:
        if path.resolve() not in listed:
            errors.append(f"Uncataloged module: {path.relative_to(ROOT)}")
    for relationship in ("dependsOn", "relatesTo"):
        for subject, target in catalog.subject_objects(term(relationship)):
            if subject not in entries or target not in entries:
                errors.append(f"Unknown module in {relationship}: {subject} -> {target}")
    for entry, path in module_paths.items():
        if path not in graphs:
            continue
        pending, loaded = [entry], set()
        definitions = {subject for subject in catalog.subjects() if subject not in entries}
        while pending:
            dependency = pending.pop()
            if dependency in loaded:
                continue
            loaded.add(dependency)
            dependency_path = module_paths.get(dependency)
            if dependency_path in graphs:
                definitions.update(graphs[dependency_path].subjects())
            pending.extend(catalog.objects(dependency, term("dependsOn")))
        referenced = {value for triple in graphs[path] for value in triple
                      if isinstance(value, uri_type) and str(value).startswith(namespace)}
        for missing in sorted(referenced - definitions, key=str):
            errors.append(f"{path.relative_to(ROOT)}: no definition in module or declared dependencies: {missing}")
    return errors


def check_licenses():
    errors = []
    expected = (ROOT / "LICENSE").read_text(encoding="utf-8")
    for package in PACKAGES:
        path = package / "LICENSE"
        if not path.is_file():
            errors.append(f"{package.relative_to(ROOT)}: missing standalone LICENSE")
        elif path.read_text(encoding="utf-8") != expected:
            errors.append(f"{path.relative_to(ROOT)}: differs from repository LICENSE")
    return errors


def check_links(markdown, graph_type, uri_type):
    errors = []
    documents = sorted({*ROOT.glob("*.md"), *ROOT.glob("docs/**/*.md"),
                        *ROOT.glob("dev/**/*.md"), *ROOT.glob("skills/**/*.md"),
                        *VENDORED.glob("**/*.md")} - set((ROOT / "dev/.venv").rglob("*.md")))
    for source in documents:
        boundary = next((package for package in [*PACKAGES, VENDORED]
                         if source.is_relative_to(package)), None)
        for token in markdown.parse(source.read_text(encoding="utf-8")):
            for child in token.children or []:
                destination = child.attrGet("href") if child.type == "link_open" else (
                    child.attrGet("src") if child.type == "image" else None)
                if destination is not None:
                    error = local_link_error(source, destination, boundary)
                    if error:
                        errors.append(error)

    for source in [ROOT / "KNOWLEDGE.ttl", *sorted((ROOT / ".knowledge").glob("*.ttl"))]:
        try:
            graph = graph_type().parse(source, format="turtle")
        except Exception as exc:
            errors.append(f"{source.relative_to(ROOT)}: {exc}")
            continue
        for predicate in ("urn:meta-prompting:file", "urn:meta-prompting:source"):
            for destination in graph.objects(None, uri_type(predicate)):
                url = urlsplit(str(destination))
                if url.scheme == "file":
                    target = Path(url2pathname(url.path))
                    if url.netloc or not target.exists():
                        errors.append(f"{source.relative_to(ROOT)}: missing local graph target: {destination}")
    for error in errors:
        print(error, file=sys.stderr)
    print(f"Local links and package isolation: {'FAIL' if errors else 'PASS'}", flush=True)
    return not errors


def main():
    try:
        from markdown_it import MarkdownIt
        from rdflib import Graph, URIRef
    except ImportError as exc:
        print(f"Missing development dependency: {exc}. Install dev/requirements.txt into dev/.venv.", file=sys.stderr)
        return 1

    validator = Path(sys.executable).parent / ("skills-ref.exe" if sys.platform == "win32" else "skills-ref")
    if not validator.is_file():
        print("Missing skills-ref. Install dev/requirements.txt into dev/.venv.", file=sys.stderr)
        return 1

    commands = [[str(validator), "validate", str(package.relative_to(ROOT))]
                for package in [*PACKAGES, VENDORED]]
    commands += [[sys.executable, str(VENDORED / "scripts/validate_graph.py"), str(graph.relative_to(ROOT))]
                 for graph in [ROOT / "KNOWLEDGE.ttl", *sorted((ROOT / ".knowledge").glob("*.ttl"))]]
    # Check staged and unstaged whitespace separately so neither hides the other.
    commands += [["git", "diff", "--check"], ["git", "diff", "--cached", "--check"]]
    passed = True
    for command in commands:
        print(f"Running: {' '.join(command)}", flush=True)
        result = subprocess.run(command, cwd=ROOT, check=False)
        passed = result.returncode == 0 and passed
    passed = check_links(MarkdownIt(), Graph, URIRef) and passed
    errors = check_graph_catalog(Graph, URIRef) + check_licenses()
    for error in errors:
        print(error, file=sys.stderr)
    print(f"Catalog dependencies and package licenses: {'FAIL' if errors else 'PASS'}", flush=True)
    passed = not errors and passed
    print("All static checks passed." if passed else "Static checks failed.", flush=True)
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
