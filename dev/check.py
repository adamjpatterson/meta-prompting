#!/usr/bin/env python3
"""Run repository static checks using the isolated development environment."""

from pathlib import Path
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
    if url.scheme or url.netloc:
        return None
    target = (source.parent / unquote(url.path)).resolve() if url.path else source.resolve()
    if boundary is not None and not target.is_relative_to(boundary.resolve()):
        return f"{source.relative_to(ROOT)}: link escapes package: {destination}"
    if not target.exists():
        return f"{source.relative_to(ROOT)}: missing link target: {destination}"
    return None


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

    for source in [ROOT / "KNOWLEDGE.ttl", *sorted((ROOT / "knowledge").glob("*.ttl"))]:
        try:
            graph = graph_type().parse(source, format="turtle")
        except Exception as exc:
            errors.append(f"{source.relative_to(ROOT)}: {exc}")
            continue
        for predicate in ("urn:meta-prompting:file", "urn:meta-prompting:source"):
            for destination in graph.objects(None, uri_type(predicate)):
                url = urlsplit(str(destination))
                if url.scheme == "file":
                    target = Path(url2pathname(unquote(url.path)))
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
                 for graph in [ROOT / "KNOWLEDGE.ttl", *sorted((ROOT / "knowledge").glob("*.ttl"))]]
    # Check staged and unstaged whitespace separately so neither hides the other.
    commands += [["git", "diff", "--check"], ["git", "diff", "--cached", "--check"]]
    passed = True
    for command in commands:
        print(f"Running: {' '.join(command)}", flush=True)
        result = subprocess.run(command, cwd=ROOT, check=False)
        passed = result.returncode == 0 and passed
    passed = check_links(MarkdownIt(), Graph, URIRef) and passed
    print("All static checks passed." if passed else "Static checks failed.", flush=True)
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
