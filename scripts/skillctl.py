#!/usr/bin/env python3
"""skillctl.py - Cross-agent skill-group sync, update, apply, and verify CLI.

Zero external dependencies (Python 3.8+ standard library only).
Supports categorized skill folders (`skills/custom/`, `skills/community/`) as well as flat `skills/`.
Supports: Antigravity, ChatGPT/Codex, Claude Code, Cursor, GitHub Copilot, Gemini CLI, OpenCode.
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

BEGIN_MARKER = "<!-- BEGIN AGENT-SKILLS MANAGED BLOCK (DO NOT EDIT DIRECTLY; managed by skillctl.py) -->"
END_MARKER = "<!-- END AGENT-SKILLS MANAGED BLOCK -->"
MANIFEST_REL = Path(".skill-group/manifest.json")
LOCAL_CLI_REL = Path(".skill-group/skillctl.py")
SKIP_NAMES = {".git", ".DS_Store", "__pycache__"}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_text(text: str) -> str:
    return sha256_bytes(text.encode("utf-8"))


def is_git_url(source: str) -> bool:
    prefixes = ("http://", "https://", "ssh://", "git@", "git://", "file://")
    return source.startswith(prefixes) or (source.endswith(".git") and not Path(source).exists())


def repo_slug(url: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "-", url.strip().rstrip("/"))
    digest = sha256_text(url.strip())[:8]
    tail = cleaned[-32:].strip("-") or "repo"
    return f"{tail}-{digest}"


def run_git(args: List[str], cwd: Optional[Path] = None, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", *args],
        cwd=str(cwd) if cwd else None,
        text=True,
        capture_output=True,
        check=check,
    )


def get_git_commit(repo_dir: Path) -> str:
    if not (repo_dir / ".git").exists():
        return "unversioned"
    res = run_git(["rev-parse", "HEAD"], cwd=repo_dir, check=False)
    if res.returncode != 0:
        return "uncommitted"
    sha = res.stdout.strip()
    dirty = run_git(["status", "--porcelain"], cwd=repo_dir, check=False)
    if dirty.returncode == 0 and dirty.stdout.strip():
        return f"{sha}-dirty"
    return sha


def resolve_source_repo(
    source: str,
    branch: str,
    workspace: Path,
    cache_dir: Path,
    pull: bool = True,
) -> Tuple[Path, str]:
    """Return (local_repo_path, normalized_source_string)."""
    if is_git_url(source):
        target = cache_dir / repo_slug(source)
        if target.exists() and (target / ".git").exists():
            if pull:
                print(f"[sync] Updating cached repository {target} (branch: {branch})...")
                run_git(["fetch", "origin", branch], cwd=target)
                run_git(["checkout", branch], cwd=target)
                run_git(["pull", "--ff-only", "origin", branch], cwd=target)
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            print(f"[sync] Cloning {source} (branch: {branch}) -> {target}...")
            run_git(["clone", "--branch", branch, "--single-branch", source, str(target)])
        return target, source

    src_path = Path(source).expanduser()
    if not src_path.is_absolute():
        candidate = (workspace / src_path).resolve()
        if candidate.exists():
            src_path = candidate
        else:
            src_path = src_path.resolve()
    else:
        src_path = src_path.resolve()

    if not (src_path / "group.json").exists():
        raise FileNotFoundError(f"group.json not found in source repository: {src_path}")

    # Store relative path if source resides inside workspace for portability across host/containers
    try:
        rel = src_path.relative_to(workspace.resolve())
        norm_source = rel.as_posix()
    except ValueError:
        norm_source = str(src_path)
    return src_path, norm_source


def load_group_config(repo_dir: Path) -> dict:
    cfg_path = repo_dir / "group.json"
    if not cfg_path.exists():
        raise FileNotFoundError(f"Missing group.json in {repo_dir}")
    return json.loads(cfg_path.read_text(encoding="utf-8"))


def parse_skill_catalog(repo_dir: Path, cfg: dict) -> List[Tuple[str, str, Path]]:
    """Return ordered list of (category, skill_name, skill_dir).

    Supports both:
      - categorized dict: {"custom": ["..."], "community": ["..."]} -> skills/<category>/<name>
      - legacy flat list: ["..."] -> skills/<name>
    """
    raw = cfg.get("skills", {})
    entries: List[Tuple[str, str, Path]] = []
    seen: Dict[str, str] = {}

    if isinstance(raw, dict):
        for category, names in raw.items():
            for name in names:
                if name in seen:
                    raise ValueError(
                        f"Duplicate skill name '{name}' in categories '{seen[name]}' and '{category}'"
                    )
                seen[name] = category
                skill_dir = repo_dir / "skills" / category / name
                entries.append((category, name, skill_dir))
    elif isinstance(raw, list):
        for name in raw:
            if name in seen:
                raise ValueError(f"Duplicate skill name '{name}' in group.json")
            seen[name] = "default"
            skill_dir = repo_dir / "skills" / name
            entries.append(("default", name, skill_dir))
    else:
        raise ValueError("group.json 'skills' must be an object of categories or a list of names")
    return entries


def render_managed_block(body: str) -> str:
    return f"{BEGIN_MARKER}\n{body.strip()}\n{END_MARKER}"


def merge_managed_block(existing: Optional[str], block: str) -> str:
    if existing is None or existing.strip() == "":
        return block + "\n"
    start = existing.find(BEGIN_MARKER)
    end = existing.find(END_MARKER)
    if start != -1 and end != -1 and end > start:
        after = end + len(END_MARKER)
        updated = existing[:start] + block + existing[after:]
        return updated if updated.endswith("\n") else updated + "\n"
    # Existing file has custom project rules without markers: prepend managed block safely
    return block + "\n\n" + existing.lstrip("\n")


def extract_managed_block(content: str) -> Optional[str]:
    start = content.find(BEGIN_MARKER)
    end = content.find(END_MARKER)
    if start == -1 or end == -1 or end <= start:
        return None
    return content[start : end + len(END_MARKER)]


def iter_skill_files(skill_dir: Path) -> List[Path]:
    files: List[Path] = []
    for root, dirs, filenames in os.walk(skill_dir):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_NAMES)
        for fname in sorted(filenames):
            if fname in SKIP_NAMES:
                continue
            files.append(Path(root) / fname)
    return files


def extract_frontmatter_field(md_text: str, field: str) -> str:
    if not md_text.startswith("---"):
        return ""
    parts = md_text.split("---", 2)
    if len(parts) < 3:
        return ""
    fm = parts[1]
    lines = fm.splitlines()
    for i, line in enumerate(lines):
        if line.startswith(f"{field}:"):
            val = line.split(":", 1)[1].strip()
            if val in (">-", "|", ">", "|-"):
                collected = []
                for nxt in lines[i + 1 :]:
                    if nxt.startswith("  ") or nxt.startswith("\t"):
                        collected.append(nxt.strip())
                    else:
                        break
                return " ".join(collected)
            return val.strip("\"'")
    return ""


def load_manifest(workspace: Path) -> Optional[dict]:
    mpath = workspace / MANIFEST_REL
    if not mpath.exists():
        return None
    return json.loads(mpath.read_text(encoding="utf-8"))


def default_repo_from_script() -> Optional[Path]:
    candidate = Path(__file__).resolve().parent.parent
    if (candidate / "group.json").exists():
        return candidate
    return None


def cmd_apply(args: argparse.Namespace) -> int:
    workspace = Path(args.workspace).expanduser().resolve()
    if not workspace.exists():
        print(f"Error: workspace does not exist: {workspace}", file=sys.stderr)
        return 1

    existing_manifest = load_manifest(workspace)
    source = args.source
    branch = args.branch
    if not source:
        if existing_manifest and existing_manifest.get("source"):
            source = existing_manifest["source"]
        else:
            local_default = default_repo_from_script()
            if local_default is not None:
                source = str(local_default)
            else:
                print("Error: --source is required when no manifest.json exists.", file=sys.stderr)
                return 1

    if not branch:
        branch = (existing_manifest or {}).get("branch") or "main"

    cache_dir = Path(args.cache_dir).expanduser().resolve()
    repo_dir, norm_source = resolve_source_repo(
        source=source,
        branch=branch,
        workspace=workspace,
        cache_dir=cache_dir,
        pull=not args.no_pull,
    )
    cfg = load_group_config(repo_dir)
    commit = get_git_commit(repo_dir)

    catalog = parse_skill_catalog(repo_dir, cfg)
    catalog_by_name = {name: (cat, path) for cat, name, path in catalog}

    if args.category:
        wanted_cats = {c.strip() for c in args.category.split(",") if c.strip()}
        selected_entries = [(cat, name, path) for cat, name, path in catalog if cat in wanted_cats]
    else:
        selected_entries = list(catalog)

    if args.skills:
        requested = [s.strip() for s in args.skills.split(",") if s.strip()]
        unknown = [s for s in requested if s not in catalog_by_name]
        if unknown:
            print(f"Error: unknown skills requested: {', '.join(unknown)}", file=sys.stderr)
            return 1
        selected_entries = [(catalog_by_name[s][0], s, catalog_by_name[s][1]) for s in requested]

    selected_skills = [name for _, name, _ in selected_entries]
    skill_categories = {name: cat for cat, name, _ in selected_entries}
    skill_targets: List[str] = list(cfg.get("skill_targets", [".agents/skills", ".claude/skills"]))
    entry_templates: Dict[str, str] = dict(cfg.get("entry_templates", {}))

    managed_files: Dict[str, dict] = {}
    actions: List[Tuple[str, str]] = []

    # 1. Sync skills into all agent skill target directories
    for category, skill_name, src_skill_dir in selected_entries:
        if not src_skill_dir.is_dir():
            print(f"Error: skill directory missing in repo: {src_skill_dir}", file=sys.stderr)
            return 1
        src_files = iter_skill_files(src_skill_dir)
        expected_rel_set = {f.relative_to(src_skill_dir).as_posix() for f in src_files}

        for target_root in skill_targets:
            dst_skill_dir = workspace / target_root / skill_name
            # Clean stale files inside this managed skill directory
            if dst_skill_dir.exists():
                for existing_file in iter_skill_files(dst_skill_dir):
                    rel_in_skill = existing_file.relative_to(dst_skill_dir).as_posix()
                    if rel_in_skill not in expected_rel_set:
                        rel_ws = existing_file.relative_to(workspace).as_posix()
                        actions.append(("DELETE", rel_ws))
                        if not args.dry_run:
                            existing_file.unlink()

            for src_file in src_files:
                rel_in_skill = src_file.relative_to(src_skill_dir)
                dst_file = dst_skill_dir / rel_in_skill
                rel_ws = dst_file.relative_to(workspace).as_posix()
                data = src_file.read_bytes()
                digest = sha256_bytes(data)
                managed_files[rel_ws] = {"mode": "full_file", "sha256": digest, "category": category}

                if not dst_file.exists():
                    actions.append(("CREATE", rel_ws))
                    if not args.dry_run:
                        dst_file.parent.mkdir(parents=True, exist_ok=True)
                        dst_file.write_bytes(data)
                        shutil.copymode(src_file, dst_file)
                elif sha256_bytes(dst_file.read_bytes()) != digest:
                    actions.append(("UPDATE", rel_ws))
                    if not args.dry_run:
                        dst_file.write_bytes(data)
                        shutil.copymode(src_file, dst_file)
                else:
                    actions.append(("UNCHANGED", rel_ws))

    # Optional prune of previously managed skills that are no longer selected
    if args.prune and existing_manifest:
        prev_skills = set(existing_manifest.get("skills", []))
        removed_skills = sorted(prev_skills - set(selected_skills))
        for skill_name in removed_skills:
            for target_root in skill_targets:
                dst_skill_dir = workspace / target_root / skill_name
                if dst_skill_dir.exists():
                    rel_ws = dst_skill_dir.relative_to(workspace).as_posix()
                    actions.append(("PRUNE", rel_ws))
                    if not args.dry_run:
                        shutil.rmtree(dst_skill_dir)

    # 2. Sync always-on agent entry files using managed fenced blocks
    for dst_rel, tmpl_rel in entry_templates.items():
        tmpl_path = repo_dir / tmpl_rel
        if not tmpl_path.exists():
            print(f"Error: template missing in repo: {tmpl_path}", file=sys.stderr)
            return 1
        block = render_managed_block(tmpl_path.read_text(encoding="utf-8"))
        block_digest = sha256_text(block)
        managed_files[dst_rel] = {"mode": "managed_block", "sha256": block_digest}

        dst_path = workspace / dst_rel
        existing_text = dst_path.read_text(encoding="utf-8") if dst_path.exists() else None
        merged = merge_managed_block(existing_text, block)

        if existing_text is None:
            actions.append(("CREATE", dst_rel))
            if not args.dry_run:
                dst_path.parent.mkdir(parents=True, exist_ok=True)
                dst_path.write_text(merged, encoding="utf-8")
        elif existing_text != merged:
            actions.append(("UPDATE", dst_rel))
            if not args.dry_run:
                dst_path.write_text(merged, encoding="utf-8")
        else:
            actions.append(("UNCHANGED", dst_rel))

    # 3. Sync local copy of skillctl.py into workspace so workspace is self-contained
    src_cli = repo_dir / "scripts" / "skillctl.py"
    if src_cli.exists():
        cli_bytes = src_cli.read_bytes()
        cli_digest = sha256_bytes(cli_bytes)
        cli_rel = LOCAL_CLI_REL.as_posix()
        managed_files[cli_rel] = {"mode": "full_file", "sha256": cli_digest}
        dst_cli = workspace / LOCAL_CLI_REL
        if not dst_cli.exists():
            actions.append(("CREATE", cli_rel))
            if not args.dry_run:
                dst_cli.parent.mkdir(parents=True, exist_ok=True)
                dst_cli.write_bytes(cli_bytes)
                os.chmod(dst_cli, 0o755)
        elif sha256_bytes(dst_cli.read_bytes()) != cli_digest:
            actions.append(("UPDATE", cli_rel))
            if not args.dry_run:
                dst_cli.write_bytes(cli_bytes)
                os.chmod(dst_cli, 0o755)
        else:
            actions.append(("UNCHANGED", cli_rel))

    # 4. Write manifest lockfile
    manifest = {
        "schema_version": 2,
        "group_name": cfg.get("name", "agent-skills"),
        "group_version": cfg.get("version", "0.0.0"),
        "source": norm_source,
        "branch": branch,
        "commit": commit,
        "synced_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "skills": selected_skills,
        "skill_categories": skill_categories,
        "skill_targets": skill_targets,
        "files": dict(sorted(managed_files.items())),
    }
    manifest_path = workspace / MANIFEST_REL
    manifest_rel = MANIFEST_REL.as_posix()
    actions.append(("UPDATE" if manifest_path.exists() else "CREATE", manifest_rel))
    if not args.dry_run:
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    prefix = "[dry-run] " if args.dry_run else ""
    print(f"{prefix}Applied skill group '{manifest['group_name']}' v{manifest['group_version']} (commit: {commit})")
    print(f"{prefix}Source: {norm_source} (branch: {branch})")
    print(f"{prefix}Workspace: {workspace}")
    for op, path in actions:
        print(f"  {op:9s} {path}")
    return 0


def cmd_update(args: argparse.Namespace) -> int:
    workspace = Path(args.workspace).expanduser().resolve()
    manifest = load_manifest(workspace)
    if not manifest:
        print(f"Error: no manifest found at {workspace / MANIFEST_REL}. Run 'apply' first.", file=sys.stderr)
        return 1
    apply_args = argparse.Namespace(
        workspace=str(workspace),
        source=args.source or manifest.get("source"),
        branch=args.branch or manifest.get("branch", "main"),
        skills=None if args.all_skills else ",".join(manifest.get("skills", [])),
        category=None,
        cache_dir=args.cache_dir,
        prune=args.prune,
        dry_run=args.dry_run,
        no_pull=False,
    )
    return cmd_apply(apply_args)


def check_workspace_files(workspace: Path, manifest: dict) -> List[Tuple[str, str]]:
    """Return list of (status, rel_path) where status is OK, MISSING, DRIFT, or MARKER_BROKEN."""
    results: List[Tuple[str, str]] = []
    for rel_path, meta in sorted(manifest.get("files", {}).items()):
        fpath = workspace / rel_path
        if not fpath.exists():
            results.append(("MISSING", rel_path))
            continue
        mode = meta.get("mode", "full_file")
        expected = meta.get("sha256", "")
        if mode == "managed_block":
            block = extract_managed_block(fpath.read_text(encoding="utf-8"))
            if block is None:
                results.append(("MARKER_BROKEN", rel_path))
            elif sha256_text(block) != expected:
                results.append(("DRIFT", rel_path))
            else:
                results.append(("OK", rel_path))
        else:
            actual = sha256_bytes(fpath.read_bytes())
            if actual != expected:
                results.append(("DRIFT", rel_path))
            else:
                results.append(("OK", rel_path))
    return results


def cmd_status(args: argparse.Namespace) -> int:
    workspace = Path(args.workspace).expanduser().resolve()
    manifest = load_manifest(workspace)
    if not manifest:
        print(f"No skill-group manifest found in {workspace} ({MANIFEST_REL}).")
        return 1

    print(f"Workspace : {workspace}")
    print(f"Group     : {manifest.get('group_name')} v{manifest.get('group_version')}")
    print(f"Source    : {manifest.get('source')} (branch: {manifest.get('branch')})")
    print(f"Synced    : {manifest.get('commit')} at {manifest.get('synced_at')}")
    cats = manifest.get("skill_categories", {})
    if cats:
        grouped: Dict[str, List[str]] = {}
        for s in manifest.get("skills", []):
            grouped.setdefault(cats.get(s, "default"), []).append(s)
        formatted = " | ".join(f"{cat}: {', '.join(names)}" for cat, names in grouped.items())
        print(f"Skills    : {formatted}")
    else:
        print(f"Skills    : {', '.join(manifest.get('skills', []))}")

    # Check local source HEAD if source is a local path
    source = manifest.get("source", "")
    if source and not is_git_url(source):
        src_path = Path(source).expanduser()
        if not src_path.is_absolute():
            src_path = (workspace / src_path).resolve()
        if src_path.exists():
            latest = get_git_commit(src_path)
            if latest != manifest.get("commit"):
                print(f"Upstream  : NEWER LOCAL COMMIT AVAILABLE ({latest})")
            else:
                print("Upstream  : up to date with local source")

    results = check_workspace_files(workspace, manifest)
    issues = [(st, p) for st, p in results if st != "OK"]
    print(f"Files     : {len(results)} managed, {len(issues)} issue(s)")
    for st, rel_path in results:
        if args.verbose or st != "OK":
            print(f"  {st:13s} {rel_path}")
    return 0 if not issues else 2


def cmd_verify(args: argparse.Namespace) -> int:
    workspace = Path(args.workspace).expanduser().resolve()
    manifest = load_manifest(workspace)
    if not manifest:
        print(f"FAIL: missing {workspace / MANIFEST_REL}", file=sys.stderr)
        return 1

    results = check_workspace_files(workspace, manifest)
    issues = [(st, p) for st, p in results if st != "OK"]
    for st, rel_path in results:
        print(f"  {st:13s} {rel_path}")
    if issues:
        print(f"FAIL: {len(issues)} managed file(s) missing or drifted.", file=sys.stderr)
        return 1
    print(f"PASS: all {len(results)} managed files match manifest ({manifest.get('commit')}).")
    return 0


def cmd_set_source(args: argparse.Namespace) -> int:
    workspace = Path(args.workspace).expanduser().resolve()
    manifest = load_manifest(workspace)
    if not manifest:
        print(f"Error: no manifest found at {workspace / MANIFEST_REL}.", file=sys.stderr)
        return 1
    old_source = manifest.get("source")
    manifest["source"] = args.new_source
    if args.branch:
        manifest["branch"] = args.branch
    mpath = workspace / MANIFEST_REL
    mpath.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Updated source in {mpath}:")
    print(f"  old: {old_source}")
    print(f"  new: {manifest['source']} (branch: {manifest.get('branch')})")
    return 0


def cmd_list(args: argparse.Namespace) -> int:
    workspace = Path(args.workspace).expanduser().resolve()
    source = args.source
    branch = args.branch or "main"
    if not source:
        manifest = load_manifest(workspace)
        if manifest and manifest.get("source"):
            source = manifest["source"]
            branch = args.branch or manifest.get("branch", "main")
        else:
            local_default = default_repo_from_script()
            if local_default is None:
                print("Error: pass --source or run inside a workspace with manifest.json.", file=sys.stderr)
                return 1
            source = str(local_default)

    cache_dir = Path(args.cache_dir).expanduser().resolve()
    repo_dir, _ = resolve_source_repo(source, branch, workspace, cache_dir, pull=False)
    cfg = load_group_config(repo_dir)
    catalog = parse_skill_catalog(repo_dir, cfg)
    print(f"Skill group: {cfg.get('name')} v{cfg.get('version')} ({repo_dir})")
    current_cat = None
    for cat, skill_name, skill_dir in catalog:
        if cat != current_cat:
            print(f"\n[{cat}]")
            current_cat = cat
        md = skill_dir / "SKILL.md"
        desc = extract_frontmatter_field(md.read_text(encoding="utf-8"), "description") if md.exists() else ""
        print(f"  - {skill_name}: {desc}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    default_cache = os.environ.get("AGENT_SKILLS_CACHE", str(Path.home() / ".cache" / "agent-skills"))
    parser = argparse.ArgumentParser(
        prog="skillctl.py",
        description="Sync, update, apply, and verify cross-agent workspace skills.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_apply = sub.add_parser("apply", help="Apply skill group to a target workspace")
    p_apply.add_argument("workspace", nargs="?", default=".", help="Target workspace directory (default: .)")
    p_apply.add_argument("--source", help="Git URL or local path of skill-group repository")
    p_apply.add_argument("--branch", help="Git branch (default: main)")
    p_apply.add_argument("--category", help="Comma-separated categories to apply (e.g. custom,community)")
    p_apply.add_argument("--skills", help="Comma-separated subset of skills to apply")
    p_apply.add_argument("--cache-dir", default=default_cache, help="Local git cache directory")
    p_apply.add_argument("--prune", action="store_true", help="Remove previously managed skills no longer selected")
    p_apply.add_argument("--no-pull", action="store_true", help="Use cached git repo without pulling")
    p_apply.add_argument("--dry-run", action="store_true", help="Show planned changes without writing files")
    p_apply.set_defaults(func=cmd_apply)

    p_update = sub.add_parser("update", help="Pull latest skill group and re-apply to workspace")
    p_update.add_argument("workspace", nargs="?", default=".", help="Target workspace directory (default: .)")
    p_update.add_argument("--source", help="Override source URL/path")
    p_update.add_argument("--branch", help="Override git branch")
    p_update.add_argument("--all-skills", action="store_true", help="Apply all skills from upstream group.json (including newly added ones)")
    p_update.add_argument("--cache-dir", default=default_cache, help="Local git cache directory")
    p_update.add_argument("--prune", action="store_true", help="Remove orphaned managed skills")
    p_update.add_argument("--dry-run", action="store_true", help="Preview update without modifying files")
    p_update.set_defaults(func=cmd_update)

    p_status = sub.add_parser("status", help="Show sync status and detect local drift")
    p_status.add_argument("workspace", nargs="?", default=".", help="Target workspace directory (default: .)")
    p_status.add_argument("-v", "--verbose", action="store_true", help="List all managed files including OK ones")
    p_status.set_defaults(func=cmd_status)

    p_verify = sub.add_parser("verify", help="Verify all managed files match manifest hashes")
    p_verify.add_argument("workspace", nargs="?", default=".", help="Target workspace directory (default: .)")
    p_verify.set_defaults(func=cmd_verify)

    p_set = sub.add_parser("set-source", help="Update upstream source URL/path in manifest.json")
    p_set.add_argument("new_source", help="New Git URL or local path")
    p_set.add_argument("workspace", nargs="?", default=".", help="Target workspace directory (default: .)")
    p_set.add_argument("--branch", help="Optional new branch name")
    p_set.set_defaults(func=cmd_set_source)

    p_list = sub.add_parser("list", help="List available skills in the skill group")
    p_list.add_argument("workspace", nargs="?", default=".", help="Workspace directory (default: .)")
    p_list.add_argument("--source", help="Git URL or local path")
    p_list.add_argument("--branch", help="Git branch")
    p_list.add_argument("--cache-dir", default=default_cache, help="Local git cache directory")
    p_list.set_defaults(func=cmd_list)

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except subprocess.CalledProcessError as exc:
        print(f"Git command failed: {' '.join(exc.cmd)}", file=sys.stderr)
        if exc.stderr:
            print(exc.stderr.strip(), file=sys.stderr)
        return 1
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
