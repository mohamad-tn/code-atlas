#!/usr/bin/env python3
"""
Code Atlas Incremental Delta Scanner (Zero External Dependencies)
Computes SHA-256 file hashes, extracts symbols/imports/events across Python,
TypeScript/JS, C# (ABP/.NET), Go, and Protobuf, updates .code-atlas/graph.json
incrementally (add/update/delete), and writes delta-pending.json for LLM summarization.
"""

import argparse
import ast
import datetime
import hashlib
import json
import os
import re
import subprocess
from pathlib import Path
from typing import Dict, List, Set, Tuple

IGNORE_DIRS = {
    ".git", ".code-atlas", "node_modules", "bin", "obj", "dist", "build",
    ".next", ".angular", "__pycache__", ".venv", "venv", "coverage"
}

CODE_EXTENSIONS = {
    ".py", ".ts", ".tsx", ".js", ".jsx", ".cs", ".go", ".proto"
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def detect_framework(rel_path: str, content: str) -> str:
    p = rel_path.lower()
    if p.endswith(".cs"):
        if "AppService" in content or "Volo.Abp" in content or "DomainService" in content:
            return "ABP / ASP.NET"
        return "C# / .NET"
    if p.endswith((".ts", ".tsx", ".js", ".jsx")):
        if "'use client'" in content or '"use client"' in content or "'use server'" in content or "/app/" in p:
            return "Next.js"
        if "@Injectable" in content or "@Component" in content or ".component.ts" in p or ".service.ts" in p:
            return "Angular"
        return "TypeScript/JS"
    if p.endswith(".go"):
        return "Go"
    if p.endswith(".py"):
        return "Python"
    if p.endswith(".proto"):
        return "Protobuf"
    return "Other"


def extract_python_symbols(content: str) -> Tuple[List[dict], List[str], List[str]]:
    symbols, imports, events = [], [], []
    try:
        tree = ast.parse(content)
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                args = [a.arg for a in node.args.args]
                symbols.append({
                    "name": node.name,
                    "line": node.lineno,
                    "signature": f"def {node.name}({', '.join(args)})"
                })
            elif isinstance(node, ast.ClassDef):
                symbols.append({
                    "name": node.name,
                    "line": node.lineno,
                    "signature": f"class {node.name}"
                })
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append(alias.name)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imports.append(node.module)
    except SyntaxError:
        pass
    return symbols[:30], sorted(set(imports))[:30], events


def extract_generic_symbols(rel_path: str, content: str) -> Tuple[List[dict], List[str], List[str]]:
    symbols, imports, events = [], [], []
    lines = content.splitlines()

    if rel_path.endswith(".cs"):
        fn_re = re.compile(r"^\s*(?:public|private|protected|internal)\s+(?:async\s+)?([\w<>\[\],\s?]+)\s+(\w+)\s*\(([^)]*)\)")
        imp_re = re.compile(r"^\s*using\s+([\w.]+);")
        evt_re = re.compile(r"PublishAsync\s*\(\s*new\s+(\w+Eto)\b|IDistributedEventHandler<(\w+)>")
    elif rel_path.endswith(".go"):
        fn_re = re.compile(r"^\s*func\s+(?:\([^)]+\)\s*)?(\w+)\s*\(([^)]*)\)")
        imp_re = re.compile(r'^\s*"([^"]+)"')
        evt_re = re.compile(r'Topic\w*\s*[:=]\s*"([^"]+)"')
    elif rel_path.endswith(".proto"):
        fn_re = re.compile(r"^\s*(?:message|service|rpc)\s+(\w+)")
        imp_re = re.compile(r'^\s*import\s+"([^"]+)";')
        evt_re = re.compile(r"^\s*message\s+(\w+Eto)\b")
    else:
        fn_re = re.compile(r"^\s*(?:export\s+)?(?:async\s+)?function\s+(\w+)\s*\(([^)]*)\)|^\s*(?:export\s+)?class\s+(\w+)")
        imp_re = re.compile(r"""from\s+['"]([^'"]+)['"]""")
        evt_re = re.compile(r"""emit\(\s*['"]([^'"]+)['"]""")

    for idx, line in enumerate(lines, start=1):
        m_fn = fn_re.match(line)
        if m_fn:
            name = next((g for g in m_fn.groups() if g), None)
            if name:
                symbols.append({"name": name, "line": idx, "signature": line.strip()[:120]})
        m_imp = imp_re.search(line)
        if m_imp:
            imports.append(m_imp.group(1))
        m_evt = evt_re.search(line)
        if m_evt:
            ev = next((g for g in m_evt.groups() if g), None)
            if ev:
                events.append(ev)

    return symbols[:30], sorted(set(imports))[:30], sorted(set(events))[:15]


def check_drift(rel_path: str, content: str, framework: str) -> List[str]:
    warnings = []
    if framework == "ABP / ASP.NET" and "AppService" in rel_path:
        if re.search(r"private\s+readonly\s+\w*DbContext\b", content):
            warnings.append("ABP Boundary Violation: AppService injects DbContext directly instead of IRepository or EventBus.")
    if framework == "Angular" and rel_path.endswith(".component.ts"):
        if "HttpClient" in content:
            warnings.append("Angular Drift: Component injects HttpClient directly instead of delegating to a Service or Store.")
    if framework == "Next.js" and ("'use client'" in content or '"use client"' in content):
        if "prisma" in content.lower() or "from 'fs'" in content:
            warnings.append("Next.js Boundary Violation: Client component references server-only module.")
    return warnings


def scan_repository(root: Path) -> Dict[str, Path]:
    files: Dict[str, Path] = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in IGNORE_DIRS]
        for fname in filenames:
            p = Path(dirpath) / fname
            if p.suffix.lower() in CODE_EXTENSIONS:
                rel = p.relative_to(root).as_posix()
                files[rel] = p
    return files


def load_graph(graph_path: Path) -> dict:
    if graph_path.exists():
        try:
            return json.loads(graph_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            pass
    return {
        "schema_version": "2.0.0",
        "updated_at": "",
        "stats": {"total_files": 0, "last_delta_files": 0, "token_savings_pct": 0},
        "nodes": {},
        "edges": [],
        "sessions": []
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Code Atlas Incremental Delta Scanner")
    parser.add_argument("--root", default=".", help="Repository root directory")
    parser.add_argument("--output-pr", default="", help="Optional path to write PR summary Markdown")
    parser.add_argument("--quiet", action="store_true", help="Suppress stdout summary")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    atlas_dir = root / ".code-atlas"
    atlas_dir.mkdir(parents=True, exist_ok=True)
    graph_path = atlas_dir / "graph.json"
    delta_path = atlas_dir / "delta-pending.json"

    graph = load_graph(graph_path)
    existing_nodes: Dict[str, dict] = graph.get("nodes", {})
    current_files = scan_repository(root)

    added, modified, deleted = [], [], []

    # Detect deleted
    for rel in list(existing_nodes.keys()):
        if rel not in current_files:
            deleted.append(rel)
            del existing_nodes[rel]

    # Detect added & modified by SHA-256
    for rel, path in current_files.items():
        file_hash = sha256_file(path)
        prev = existing_nodes.get(rel)
        if prev is None or prev.get("sha256") != file_hash:
            content = path.read_text(encoding="utf-8", errors="replace")
            framework = detect_framework(rel, content)
            if rel.endswith(".py"):
                symbols, imports, events = extract_python_symbols(content)
            else:
                symbols, imports, events = extract_generic_symbols(rel, content)
            drift = check_drift(rel, content, framework)

            node_entry = {
                "file": rel,
                "sha256": file_hash,
                "framework": framework,
                "symbols": symbols,
                "imports": imports,
                "events": events,
                "drift_warnings": drift,
                "churn_count": (prev.get("churn_count", 0) + 1) if prev else 1,
                "pm_summary": prev.get("pm_summary", "") if prev else "",
                "qa_notes": prev.get("qa_notes", "") if prev else ""
            }
            existing_nodes[rel] = node_entry
            if prev is None:
                added.append(rel)
            else:
                modified.append(rel)

    total = len(current_files)
    changed = len(added) + len(modified) + len(deleted)
    savings = round((1 - (len(added) + len(modified)) / max(total, 1)) * 100) if total else 100

    graph["updated_at"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    graph["stats"] = {
        "total_files": total,
        "last_delta_files": changed,
        "token_savings_pct": max(0, savings)
    }
    graph["nodes"] = existing_nodes

    session_record = {
        "timestamp": graph["updated_at"],
        "added": added,
        "modified": modified,
        "deleted": deleted
    }
    if changed > 0:
        graph.setdefault("sessions", []).append(session_record)
        graph["sessions"] = graph["sessions"][-20:]

    graph_path.write_text(json.dumps(graph, indent=2, ensure_ascii=False), encoding="utf-8")

    delta_payload = {
        "stats": graph["stats"],
        "added": [existing_nodes[f] for f in added],
        "modified": [existing_nodes[f] for f in modified],
        "deleted": deleted
    }
    delta_path.write_text(json.dumps(delta_payload, indent=2, ensure_ascii=False), encoding="utf-8")

    if args.output_pr:
        pr_md = [
            "### Code Atlas Impact Summary",
            f"- **Scanned Delta:** {len(added) + len(modified)} / {total} files ({savings}% token savings)",
            f"- **Added:** {len(added)} | **Modified:** {len(modified)} | **Deleted:** {len(deleted)}",
        ]
        drift_hits = [
            f"  - `{f}`: {w}"
            for f in added + modified
            for w in existing_nodes[f].get("drift_warnings", [])
        ]
        if drift_hits:
            pr_md.append("- **Architectural Drift Warnings:**")
            pr_md.extend(drift_hits)
        Path(args.output_pr).write_text("\n".join(pr_md) + "\n", encoding="utf-8")

    if not args.quiet:
        print(f"[Code Atlas] Total: {total} | Added: {len(added)} | Modified: {len(modified)} | Deleted: {len(deleted)} | Token Savings: {savings}%")


if __name__ == "__main__":
    main()
