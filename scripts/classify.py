"""Three-tier file classifier for init-project skill.

Usage: python classify.py --root <project_root> [--dry-run]
Outputs a JSON plan mapping source paths to target subdirectories under raw/.
"""

import argparse
import json
import os
import sys
from pathlib import Path

# Tier 1: extension → raw/ subdirectory mapping
EXT_MAP = {
    # pics
    ".png": "pics", ".jpg": "pics", ".jpeg": "pics", ".gif": "pics",
    ".svg": "pics", ".bmp": "pics", ".webp": "pics", ".psd": "pics",
    ".ai": "pics", ".eps": "pics", ".ico": "pics", ".tiff": "pics",
    ".tif": "pics", ".heic": "pics", ".raw": "pics",
    # docs
    ".pdf": "docs", ".docx": "docs", ".doc": "docs", ".pptx": "docs",
    ".ppt": "docs", ".xlsx": "docs", ".xls": "docs", ".txt": "docs",
    ".md": "docs", ".rtf": "docs", ".odt": "docs", ".pages": "docs",
    # data
    ".csv": "data", ".json": "data", ".xml": "data", ".yaml": "data",
    ".yml": "data", ".sql": "data", ".db": "data", ".sqlite": "data",
    ".zip": "data", ".rar": "data", ".7z": "data", ".tar": "data",
    ".gz": "data", ".xmind": "data", ".toml": "data", ".ini": "data",
    ".cfg": "data", ".conf": "data", ".log": "data",
}


# Pre-tier: process file detection (runs before Tier 1)
PROCESS_SCRIPT_EXTS = {".py", ".sh", ".bat", ".ps1", ".js", ".ts", ".rb", ".r", ".ipynb"}
PROCESS_TEST_KEYWORDS = ["test", "spec", "测试"]
PROCESS_DRAFT_KEYWORDS = ["draft", "草稿", "note", "笔记", "todo", "tmp", "temp"]
PROCESS_CONFIG_FILES = {".gitignore", ".env", "Makefile", "Dockerfile", "docker-compose.yml", ".editorconfig"}

def classify_process(filepath: Path) -> str | None:
    name_lower = filepath.name.lower()
    ext = filepath.suffix.lower()
    if ext in PROCESS_SCRIPT_EXTS or ext == ".ipynb":
        return "scripts"
    if any(kw in name_lower for kw in PROCESS_TEST_KEYWORDS):
        return "tests"
    if any(kw in name_lower for kw in PROCESS_DRAFT_KEYWORDS):
        return "rules"
    if name_lower in PROCESS_CONFIG_FILES:
        return "rules"
    return None

# Magic bytes signatures for Tier 2 binary sniffing
MAGIC_SIGS = [
    (b"\x89PNG\r\n\x1a\n", "pics"),
    (b"\xff\xd8\xff", "pics"),
    (b"GIF8", "pics"),
    (b"BM", "pics"),
    (b"RIFF", "data"),       # WAV/AVI/WebP — generic data
    (b"%PDF", "docs"),
    (b"PK\x03\x04", "data"),  # ZIP/DOCX/XLSX/PPTX
    (b"\xd0\xcf\x11\xe0", "docs"),  # OLE2 (old .doc/.xls/.ppt)
    (b"\x00\x00\x01\xba", "data"),
    (b"\x00\x00\x01\xb3", "data"),
    (b"ftyp", "data"),       # MP4/MOV
    (b"\x1a\x45\xdf\xa3", "data"),  # WebM/MKV
    (b"ID3", "data"),        # MP3
    (b"OggS", "data"),       # OGG
    (b"fLaC", "data"),       # FLAC
    (b"Rar!\x1a\x07", "data"),
    (b"\x1f\x8b", "data"),   # gzip
    (b"7z\xbc\xaf\x27\x1c", "data"),
]

SIZE_LIMIT = 100 * 1024 * 1024  # 100 MB — skip Tier 2 beyond this


def tier1_ext(filepath: Path) -> str | None:
    ext = filepath.suffix.lower()
    return EXT_MAP.get(ext)


def tier2_content(filepath: Path) -> str | None:
    if filepath.stat().st_size > SIZE_LIMIT:
        return None  # too large, skip
    try:
        with open(filepath, "rb") as f:
            head = f.read(64)
    except (OSError, PermissionError):
        return None
    for sig, target in MAGIC_SIGS:
        if head.startswith(sig):
            return target
    # Try as text: if decode succeeds, likely a doc/data
    try:
        text = head.decode("utf-8", errors="ignore").strip()
        if text and len(text) > 2:
            if text.startswith("<!DOCTYPE") or text.startswith("<html"):
                return "docs"
            if text.startswith("<?xml"):
                return "data"
            return "docs"
    except Exception:
        pass
    return None


def classify(root: Path) -> dict[str, str]:
    """Return {relpath: raw_subdir} for files to move."""
    exclude_dirs = {"raw", "process", "output", ".git", ".codex", "__pycache__",
                    "node_modules", ".venv", "venv", ".idea", ".vscode"}
    plan = {}

    for entry in root.rglob("*"):
        if not entry.is_file():
            continue
        # Skip excluded dirs
        parts = entry.relative_to(root).parts
        if any(p in exclude_dirs for p in parts):
            continue
        # Skip hidden files at root
        if entry.name.startswith(".") and entry.parent == root:
            continue

        rel = str(entry.relative_to(root))

        # Pre-tier: check if this is a process file
        proc_sub = classify_process(entry)
        if proc_sub is not None:
            plan[rel] = f"process/{proc_sub}"
            continue

        # Tier 1: extension match
        target = tier1_ext(entry)
        if target is None:
            target = tier2_content(entry)
        if target is None:
            target = "others"
        plan[rel] = target

    return plan


def main():
    parser = argparse.ArgumentParser(description="Three-tier file classifier")
    parser.add_argument("--root", required=True, help="Project root path")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"Error: {root} is not a directory", file=sys.stderr)
        sys.exit(1)

    plan = classify(root)
    # Group by target for readability
    summary = {}
    for src, target in sorted(plan.items()):
        # Normalize process/ paths
        if target.startswith("process/"):
            key = target
        else:
            key = target
        summary.setdefault(key, []).append(src)

    output = {
        "plan": plan,
        "summary": {k: len(v) for k, v in summary.items()},
        "details": summary,
    }
    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
