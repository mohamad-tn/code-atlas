"""Regression tests for Git-aware scans rooted below a monorepo root."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = [sys.executable, str(ROOT / "skills/code-atlas/scripts/atlas.py")]
NODE = shutil.which("node")
JS = [NODE, str(ROOT / "skills/code-atlas/scripts/atlas.mjs")] if NODE else None
GIT = shutil.which("git")


def run(command, cwd=None):
    return subprocess.run(command, cwd=cwd, capture_output=True, text=True,
                          encoding="utf-8", check=True)


def git(repo, *args):
    return run([GIT, "-c", "user.email=atlas-test@example.invalid",
                "-c", "user.name=Code Atlas test", "-c", "commit.gpgsign=false", *args], cwd=repo)


def write(repo, relative, text):
    path = repo / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, "utf-8")
    return path


def normalized_graph(path):
    graph = json.loads(path.read_text("utf-8"))
    graph.pop("updated_at", None)
    for session in graph.get("sessions", []):
        session.pop("at", None)
    return graph


@unittest.skipUnless(GIT, "git required")
class NestedGitRootTests(unittest.TestCase):
    def make_repo(self, root):
        repo = root / "repo"
        write(repo, "packages/service/package.json", '{"name":"service","version":"1"}\n')
        write(repo, "packages/service/src/shared.ts", "export const value = 1;\n")
        write(repo, "packages/service/src/old.ts", "export const retired = 1;\n")
        write(repo, "packages/service/src/consumer.ts",
              "import { value } from './shared';\n"
              "import { retired } from './old';\n"
              "export const result = value + retired;\n")
        write(repo, "packages/service/src/consumer.test.ts",
              "import { result } from './consumer';\n"
              "test('consumer', () => result);\n")
        write(repo, "packages/neighbor/src/shared.ts", "export const neighbor = 1;\n")
        write(repo, "package-lock.json", '{"lockfileVersion":3}\n')
        write(repo, "single", "first version\n")
        write(repo, ".github/CODEOWNERS",
              "packages/service/src/** @service-team\npackages/service/src/shared.ts @service-owner\n"
              "single/** @directory-contents-owner\n")
        git(repo, "init", "-q", "-b", "main")
        git(repo, "add", "-A")
        git(repo, "commit", "-qm", "baseline")
        return repo, repo / "packages/service"

    def scan(self, tool, nested, summary):
        result = run([*tool, "scan", "--root", str(nested), "--since", "main",
                      "--pr-summary", str(summary)])
        delta = json.loads((nested / ".code-atlas/delta-pending.json").read_text("utf-8"))
        return result, delta, summary.read_text("utf-8")

    def edit_feature(self, repo):
        git(repo, "checkout", "-qb", "feature")
        write(repo, "packages/service/src/shared.ts", "export const value = 2;\n")
        (repo / "packages/service/src/old.ts").unlink()
        write(repo, "packages/service/package.json", '{"name":"service","version":"2"}\n')
        write(repo, "packages/neighbor/src/shared.ts", "export const neighbor = 2;\n")
        write(repo, "package-lock.json", '{"lockfileVersion":3,"changed":true}\n')
        write(repo, "single", "second version\n")
        git(repo, "add", "-A")
        git(repo, "commit", "-qm", "change nested, sibling, manifest and deletion")

    def assert_safe_delta(self, delta, summary):
        self.assertEqual(delta["changed"], ["src/shared.ts"])
        self.assertEqual(delta["deleted"], ["src/old.ts"])
        reasons = {(item["path"], item["reason"]) for item in delta["unmapped_changes"]}
        self.assertIn(("package.json", "not-indexed"), reasons)
        self.assertIn(("packages/neighbor/src/shared.ts", "outside-scan-root"), reasons)
        self.assertIn(("package-lock.json", "outside-scan-root"), reasons)
        self.assertTrue(delta["full_suite_recommended"])
        impacted = {item["file"] for item in delta["impact"]["impacted"]}
        self.assertIn("src/consumer.ts", impacted)
        self.assertIn("src/consumer.test.ts", delta["impact"]["tests"])
        self.assertIn("Broader validation recommended", summary)
        self.assertIn("src/old.ts", summary)
        self.assertIn("package.json", summary)
        self.assertIn("packages/neighbor/src/shared.ts", summary)
        self.assertIn("package-lock.json", summary)
        self.assertIn("single", summary)
        self.assertNotIn("@directory-contents-owner", summary)
        self.assertIn("@service-team", summary)
        self.assertIn("@service-owner", summary)
        self.assertIn("Code Atlas test", summary)

    def test_nested_root_unmapped_paths_and_deleted_edges(self):
        with tempfile.TemporaryDirectory() as directory:
            repo, nested = self.make_repo(Path(directory))
            run([*PY, "scan", "--root", str(nested)])
            self.edit_feature(repo)
            _, delta, summary = self.scan(PY, nested, Path(directory) / "python-pr.md")
            self.assert_safe_delta(delta, summary)

    @unittest.skipUnless(NODE, "node required for Python/Node parity")
    def test_nested_root_python_node_parity_including_deleted_edges(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            repo, nested = self.make_repo(root)
            run([*PY, "scan", "--root", str(nested)])
            self.edit_feature(repo)
            _, py_delta, py_summary = self.scan(PY, nested, root / "python-pr.md")
            py_graph = normalized_graph(nested / ".code-atlas/graph.json")
            self.assert_safe_delta(py_delta, py_summary)

            git(repo, "checkout", "-q", "main")
            shutil.rmtree(nested / ".code-atlas")
            run([*JS, "scan", "--root", str(nested)])
            git(repo, "checkout", "-q", "feature")
            _, js_delta, js_summary = self.scan(JS, nested, root / "node-pr.md")
            js_graph = normalized_graph(nested / ".code-atlas/graph.json")

            self.assertEqual(py_delta, js_delta)
            self.assertEqual(py_summary, js_summary)
            self.assertEqual(py_graph, js_graph)

    def test_nested_root_outside_documentation_only_changes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            repo, nested = self.make_repo(root)
            run([*PY, "scan", "--root", str(nested)])
            git(repo, "checkout", "-qb", "feature")
            write(repo, "docs/guide.html", "<h1>Guide</h1>\n")
            write(repo, "LICENSE", "Sample license text\n")
            git(repo, "add", "-A")
            git(repo, "commit", "-qm", "outside-root documentation")

            _, py_delta, py_summary = self.scan(PY, nested, root / "python-pr.md")
            self.assertFalse(py_delta["full_suite_recommended"])
            self.assertEqual(
                {item["path"] for item in py_delta["unmapped_changes"]},
                {"docs/guide.html", "LICENSE"},
            )
            self.assertTrue(all(item["reason"] == "outside-scan-root" for item in py_delta["unmapped_changes"]))
            self.assertNotIn("Broader validation recommended", py_summary)
            if NODE:
                _, js_delta, js_summary = self.scan(JS, nested, root / "node-pr.md")
                self.assertEqual(py_delta, js_delta)
                self.assertEqual(py_summary, js_summary)


if __name__ == "__main__":
    unittest.main()
