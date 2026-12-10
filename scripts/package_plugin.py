#!/usr/bin/env python3
"""Build a versioned skills-only plugin from the eight pinned BKC skill blobs."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import posixpath
import re
import subprocess
from zipfile import ZipFile, ZipInfo


ROOT = Path(__file__).resolve().parents[1]
NAME = "bahay-kubo-creations"
SKILLS = (
    "bkc-studio", "bkc-handover", "bkc-storyboard", "bkc-visual-production",
    "bkc-higgsfield", "bkc-qa", "bkc-post-production", "bkc-publishing",
)
SOURCE_PATHS = {f".agents/skills/{name}/SKILL.md": name for name in SKILLS}
SCHEMA = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
REPO_FILES = {"AGENTS.md", "COLLABORATION.md", "DEVELOPMENT-STATUS.md", "QUICKSTART.md"}
REPO_DIRS = {"handover", "playbook", "scripts", "style", "templates"}
LINK = re.compile(r"\[([^\]\n]+)\]\(([^ )\n]+)\)")
SENSITIVE = re.compile(
    r"/(?:Users|home|private/tmp)/|file://|\.local\.(?:json|env)|"
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----|github_pat_[\w]+|gh[pousr]_[A-Za-z0-9]{20,}|"
    r"sk-[A-Za-z0-9_-]{20,}|[?&](?:X-Amz-Signature|sig|token)=",
    re.IGNORECASE,
)
CONTEXT = (
    "## Packaged skill and repository access\n\n"
    "Repository references below are paths from the Bahay Kubo Creations checkout root "
    "with optional heading anchors. Sibling skill links refer to the installed bundle. "
    "Use only an explicitly authorized checkout or approved excerpts. This package confers "
    "no filesystem, tool, provider or release permissions. If access is missing, report "
    "the missing input and pass the local check to Codex or request authorized excerpts. "
    "Keep unverified results and approvals pending.\n\n"
)


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args])


def committed_file(revision, path):
    entry = git("ls-tree", revision, "--", path).decode()
    if not entry.startswith("100644 blob ") and not entry.startswith("100755 blob "):
        raise ValueError(f"Expected a regular committed file: {path}")
    return git("show", f"{revision}:{path}")


def render_skill(revision, source_path, raw):
    text = raw.decode("utf-8")
    name = SOURCE_PATHS[source_path]
    frontmatter = re.match(
        r"\A---\nname: ([a-z0-9-]+)\ndescription: (\S[^\n]*)\n---\n\n(#[^\n]+\n\n)", text
    )
    if not frontmatter or frontmatter[1] != name:
        raise ValueError(f"Invalid canonical skill frontmatter: {source_path}")

    def convert_link(match):
        label, target = match.groups()
        if target.startswith("https://"):
            return match[0]
        if target.startswith("#"):
            return match[0]
        path, marker, anchor = target.partition("#")
        resolved = posixpath.normpath(posixpath.join(posixpath.dirname(source_path), path))
        if resolved in SOURCE_PATHS:
            return f"[{label}](../{SOURCE_PATHS[resolved]}/SKILL.md{marker}{anchor})"
        if resolved not in REPO_FILES and resolved.split("/")[0] not in REPO_DIRS:
            raise ValueError(f"Unapproved reference in {name}: {resolved}")
        reference = committed_file(revision, resolved).decode("utf-8")
        if marker:
            headings = re.findall(r"^#{1,6}\s+([^\n]+)$", reference, re.MULTILINE)
            slugs = {re.sub(r"[^\w -]", "", heading.lower()).strip().replace(" ", "-") for heading in headings}
            if anchor not in slugs:
                raise ValueError(f"Missing heading: {resolved}#{anchor}")
        return f"{label} (`{resolved}{marker}{anchor}`)"

    rendered = text[:frontmatter.end()] + CONTEXT + LINK.sub(convert_link, text[frontmatter.end():])
    if SENSITIVE.search(rendered):
        raise ValueError(f"Sensitive content pattern in {source_path}")
    return rendered.encode("utf-8")


def json_bytes(value):
    return (json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode()


def build(revision, version, output):
    if not re.fullmatch(r"[a-f0-9]{40}", revision) or git("rev-parse", f"{revision}^{{commit}}").decode().strip() != revision:
        raise ValueError("Provide the full SHA-1 of the reviewed commit.")
    if not re.fullmatch(r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)", version):
        raise ValueError("Provide a version in MAJOR.MINOR.PATCH form.")
    manifest = {
        "$schema": SCHEMA,
        "name": NAME,
        "version": version,
        "description": (
            "A reusable digital storytelling production toolkit for Filipino cultural heritage, "
            "nostalgia, personal memories and immersive visual storytelling."
        ),
        "extensions": {"com.openai": {"interface": {"displayName": "Bahay Kubo Creations"}}},
    }
    files = {"plugin.json": json_bytes(manifest)}
    provenance = {"revision": revision, "version": version, "skills": {}}
    for path, name in SOURCE_PATHS.items():
        raw = committed_file(revision, path)
        member = f"skills/{name}/SKILL.md"
        rendered = render_skill(revision, path, raw)
        files[member] = rendered
        provenance["skills"][member] = {
            "source_sha256": sha256(raw).hexdigest(),
            "packaged_sha256": sha256(rendered).hexdigest(),
        }

    output.mkdir(mode=0o700, parents=True, exist_ok=False)
    archive = output / f"{NAME}-{version}.zip"
    with ZipFile(archive, "x") as bundle:
        for member, content in sorted(files.items()):
            # Stored ZIP members with fixed timestamps and modes contain no host metadata.
            entry = ZipInfo(member)
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            bundle.writestr(entry, content)
            target = output / NAME / member
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
    provenance["zip_sha256"] = sha256(archive.read_bytes()).hexdigest()
    (output / "provenance.json").write_bytes(json_bytes(provenance))
    return archive


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--revision", required=True, help="Full reviewed Git commit SHA.")
    parser.add_argument("--version", required=True)
    parser.add_argument("--output", required=True, type=Path, help="New private output directory.")
    args = parser.parse_args()
    try:
        print(build(args.revision, args.version, args.output))
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Packaging failed: {error}\n")


if __name__ == "__main__":
    main()
