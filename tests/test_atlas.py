"""End-to-end tests for both scanners. Run: python3 -m unittest discover -s tests -v"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from urllib.parse import unquote

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent / "skills" / "code-atlas"
PY = [sys.executable, str(SKILL / "scripts" / "atlas.py")]
NODE = shutil.which("node")
JS = [NODE, str(SKILL / "scripts" / "atlas.mjs")] if NODE else None
FIXTURE = HERE / "fixtures" / "polyglot"
GIT = shutil.which("git")
NPM = shutil.which("npm")


def run(cmd, cwd=None, check=True, env=None):
    return subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, encoding="utf-8", check=check)


def git(repo, *args):
    run([GIT, "-c", "user.email=t@t", "-c", "user.name=t", "-c", "commit.gpgsign=false", *args], cwd=repo)


def normalized(graph_path):
    g = json.loads(Path(graph_path).read_text("utf-8"))
    g.pop("updated_at")
    for s in g["sessions"]:
        s.pop("at")
    return g


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.repo = self.tmp / "repo"
        shutil.copytree(FIXTURE, self.repo)
        if GIT:
            git(self.repo, "init", "-q", "-b", "main")
            git(self.repo, "add", "-A")
            git(self.repo, "commit", "-qm", "init")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def scan(self, tool=PY, *extra):
        return run([*tool, "scan", "--root", str(self.repo), *extra])

    def graph(self):
        return json.loads((self.repo / ".code-atlas" / "graph.json").read_text("utf-8"))

    def edges(self):
        return {(e["from"], e["to"], e["kind"]) for e in self.graph()["edges"]}


class ScanTests(Base):
    def test_edges_across_languages(self):
        self.scan()
        e = self.edges()
        expected = {
            ("web/app/checkout/page.tsx", "web/lib/cart.ts", "import"),        # tsconfig alias
            ("web/lib/cart.ts", "web/lib/format.ts", "import"),                # relative
            ("web/tests/cart.test.ts", "web/lib/cart.ts", "import"),
            ("web/lib/pay.js", "web/lib/bus.js", "import"),                    # require()
            ("web/lib/pay.js", "web/lib/bus.js", "event"),                     # emit -> on
            ("api/Orders/OrderAppService.cs", "api/Orders/Contracts.cs", "ref"),
            ("api/Orders/OrderAppService.cs", "api/Inventory/StockHandler.cs", "event"),
            ("svc/cmd/main.go", "svc/inventory/store.go", "import"),           # go.mod module
            ("py/pkg/pricing.py", "py/pkg/util.py", "import"),                 # relative python
            ("py/tests/test_pricing.py", "py/pkg/pricing.py", "import"),
            ("proto/orders.proto", "proto/common.proto", "import"),
        }
        self.assertTrue(expected <= e, expected - e)

    def test_workspace_package_resolution_and_manager_parity(self):
        additions = {
            "packages/core/src/index.ts": "export const core = 1;\n",
            "packages/core/src/deep/feature.ts": "export const feature = 1;\n",
            "packages/ui/src/index.ts": "export const ui = 1;\n",
            "packages/ui/src/button.ts": "export const button = 1;\n",
            "packages/ui/src/components/card.ts": "export const card = 1;\n",
            "packages/plain/src/index.ts": "export const plain = 1;\n",
            "packages/traversal/src/index.ts": "export const traversal = 1;\n",
            "packages/alias-target/src/index.ts": "export const aliased = 1;\n",
            "packages/excluded/package.json": json.dumps({"name": "@atlas/excluded", "exports": {".": "./src/index.ts"}}),
            "packages/excluded/src/index.ts": "export const excluded = 1;\n",
            "packages/plain/package.json": json.dumps({"name": "@atlas/plain", "main": "src/index.ts"}),
            "packages/traversal/package.json": json.dumps({"name": "@atlas/traversal", "main": "../../web/lib/format.ts"}),
            "packages/alias-target/package.json": json.dumps({"name": "@atlas/alias-target", "exports": {".": "./src/index.ts"}}),
            "packages/special/package.json": json.dumps({"name": "constructor"}),
            "packages/special/index.ts": "export const special = 1;\n",
            "web/lib/workspace-consumer.ts": (
                "import { core } from '@atlas/core';\n"
                "import { feature } from '@atlas/core/deep/feature';\n"
                "import { escaped } from '@atlas/core/escape';\n"
                "import { ui } from '@atlas/ui';\n"
                "import { button } from '@atlas/ui/button';\n"
                "import { card } from '@atlas/ui/components/card';\n"
                "import { hidden } from '@atlas/ui/private';\n"
                "import { plain } from '@atlas/plain';\n"
                "import { traversal } from '@atlas/traversal';\n"
                "import { aliased } from '@atlas/alias-target';\n"
                "import { special } from 'constructor';\n"
                "import { excluded } from '@atlas/excluded';\n"
                "import external from 'third-party';\n"
                "import { cart } from '@/lib/cart';\n"
                "export const result = core + feature + escaped + ui + button + card + hidden + plain + traversal + aliased + special + excluded + external + cart;\n"
            ),
        }
        for relative, source in additions.items():
            target = self.repo / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(source, "utf-8")

        variants = (
            ("npm", {"private": True, "workspaces": ["packages/*", "!packages/excluded"]}, None, True),
            ("yarn", {"private": True, "workspaces": {"packages": ["packages/*", "!packages/excluded"]}}, None, False),
            ("pnpm", {"private": True}, "packages:\n  - 'packages/*' # workspace packages\n  - '!packages/excluded'\n", False),
        )
        expected = {
            ("web/lib/workspace-consumer.ts", "packages/core/src/index.ts", "import"),
            ("web/lib/workspace-consumer.ts", "packages/core/src/deep/feature.ts", "import"),
            ("web/lib/workspace-consumer.ts", "packages/ui/src/index.ts", "import"),
            ("web/lib/workspace-consumer.ts", "packages/ui/src/button.ts", "import"),
            ("web/lib/workspace-consumer.ts", "packages/ui/src/components/card.ts", "import"),
            ("web/lib/workspace-consumer.ts", "packages/plain/src/index.ts", "import"),
            ("web/lib/workspace-consumer.ts", "web/lib/format.ts", "import"),
            ("web/lib/workspace-consumer.ts", "packages/special/index.ts", "import"),
            ("web/lib/workspace-consumer.ts", "web/lib/cart.ts", "import"),
        }
        (self.repo / "tsconfig.json").write_text(json.dumps({"compilerOptions": {"baseUrl": ".", "paths": {"@/*": ["web/*"], "@atlas/alias-target": ["web/lib/format.ts"]}}}), "utf-8")
        for name, manifest, pnpm, bom in variants:
            with self.subTest(workspace_manager=name):
                package_file = self.repo / "package.json"
                package_file.write_text(("\ufeff" if bom else "") + json.dumps(manifest), "utf-8")
                pnpm_file = self.repo / "pnpm-workspace.yaml"
                if pnpm is None:
                    pnpm_file.unlink(missing_ok=True)
                else:
                    pnpm_file.write_text(pnpm, "utf-8")
                shutil.rmtree(self.repo / ".code-atlas", ignore_errors=True)
                self.scan(PY)
                py_graph = normalized(self.repo / ".code-atlas" / "graph.json")
                edges = {(e["from"], e["to"], e["kind"]) for e in py_graph["edges"]}
                self.assertTrue(expected <= edges, expected - edges)
                self.assertIn(("web/lib/workspace-consumer.ts", "web/lib/format.ts", "import"), edges)
                self.assertNotIn(("web/lib/workspace-consumer.ts", "packages/alias-target/src/index.ts", "import"), edges)
                self.assertNotIn(("web/lib/workspace-consumer.ts", "packages/ui/src/private.ts", "import"), edges)
                self.assertNotIn(("web/lib/workspace-consumer.ts", "packages/excluded/src/index.ts", "import"), edges)
                if NODE:
                    shutil.rmtree(self.repo / ".code-atlas", ignore_errors=True)
                    self.scan(JS)
                    js_graph = normalized(self.repo / ".code-atlas" / "graph.json")
                    self.assertEqual(py_graph, js_graph)

    def test_duplicate_workspace_package_names_are_not_guessed(self):
        additions = {
            "packages/core/src/index.ts": "export const core = 1;\n",
            "packages/duplicate/package.json": json.dumps({"name": "@atlas/core", "exports": {".": "./src/index.ts"}}),
            "packages/duplicate/src/index.ts": "export const duplicate = 1;\n",
            "web/lib/ambiguous.ts": "import { core } from '@atlas/core';\nexport const result = core;\n",
        }
        for relative, source in additions.items():
            target = self.repo / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(source, "utf-8")
        self.scan(PY)
        py_graph = normalized(self.repo / ".code-atlas" / "graph.json")
        edges = {(e["from"], e["to"], e["kind"]) for e in py_graph["edges"]}
        self.assertFalse(any(edge[0] == "web/lib/ambiguous.ts" and edge[2] == "import" for edge in edges))
        if NODE:
            shutil.rmtree(self.repo / ".code-atlas", ignore_errors=True)
            self.scan(JS)
            js_graph = normalized(self.repo / ".code-atlas" / "graph.json")
            self.assertEqual(py_graph, js_graph)

    def test_inline_pnpm_workspace_yaml_is_not_interpreted(self):
        additions = {
            "packages/tool/package.json": json.dumps({"name": "@atlas/tool", "exports": {".": "./src/index.ts"}}),
            "packages/tool/src/index.ts": "export const tool = 1;\n",
            "web/lib/inline-pnpm.ts": "import { tool } from '@atlas/tool';\nexport const result = tool;\n",
        }
        for relative, source in additions.items():
            target = self.repo / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(source, "utf-8")
        (self.repo / "package.json").write_text(json.dumps({"private": True}), "utf-8")
        (self.repo / "pnpm-workspace.yaml").write_text("packages: [packages/*]\n", "utf-8")
        self.scan(PY)
        py_graph = normalized(self.repo / ".code-atlas" / "graph.json")
        edges = {(e["from"], e["to"], e["kind"]) for e in py_graph["edges"]}
        self.assertFalse(any(edge[0] == "web/lib/inline-pnpm.ts" and edge[2] == "import" for edge in edges))
        if NODE:
            shutil.rmtree(self.repo / ".code-atlas", ignore_errors=True)
            self.scan(JS)
            js_graph = normalized(self.repo / ".code-atlas" / "graph.json")
            self.assertEqual(py_graph, js_graph)

    def test_frameworks_and_drift(self):
        additions = {
            "api/Http/OrdersController.cs": "using Microsoft.AspNetCore.Mvc;\npublic class OrdersController {}\n",
            "api/Core/DomainModel.cs": "namespace Shop.Core;\npublic class DomainModel {}\n",
            "web/react/App.tsx": "import React from 'react';\nexport const App = () => <main />;\n",
            "web/server/app.js": "import express from 'express';\nexport const app = express();\n",
        }
        for relative, source in additions.items():
            target = self.repo / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(source, "utf-8")
        self.scan()
        f = self.graph()["files"]
        self.assertEqual(f["api/Orders/OrderAppService.cs"]["framework"], "abp")
        self.assertEqual(f["api/Http/OrdersController.cs"]["framework"], "aspnet")
        self.assertEqual(f["api/Core/DomainModel.cs"]["framework"], "dotnet")
        self.assertEqual(f["admin/src/app/stock.component.ts"]["framework"], "angular")
        self.assertEqual(f["web/app/checkout/page.tsx"]["framework"], "nextjs")
        self.assertEqual(f["web/react/App.tsx"]["framework"], "react")
        self.assertEqual(f["web/server/app.js"]["framework"], "node-server")
        self.assertTrue(any(d.startswith("layer-bypass") for d in f["api/Orders/OrderAppService.cs"]["drift"]))
        self.assertTrue(any(d.startswith("component-uses-httpclient") for d in f["admin/src/app/stock.component.ts"]["drift"]))
        self.assertIn("client-imports-server-only: @prisma/client", f["web/app/checkout/page.tsx"]["drift"])
        self.assertTrue(f["web/tests/cart.test.ts"]["test"])
        self.assertFalse(f["web/lib/cart.ts"]["test"])

    def test_node_maps_handle_source_derived_prototype_keys(self):
        (self.repo / "api/Orders/SpecialTypes.cs").write_text(
            "namespace Shop.Orders;\npublic class constructor {}\npublic class toString {}\npublic class __proto__ {}\n", "utf-8")
        (self.repo / "api/Orders/SpecialUser.cs").write_text(
            "namespace Shop.Orders;\n// constructor toString __proto__\n"
            "public class SpecialUser { public void Use() { var a = typeof(constructor); "
            "var b = typeof(toString); var c = typeof(__proto__); } }\n", "utf-8")
        (self.repo / "svc/constructor").mkdir(parents=True)
        (self.repo / "svc/constructor/store.go").write_text("package constructor\ntype Store struct{}\n", "utf-8")
        (self.repo / "svc/cmd/prototype_main.go").write_text(
            'package main\nimport _ "example.com/shop/svc/constructor"\n', "utf-8")
        (self.repo / "web/lib/prototype-publish.js").write_text(
            "publish('constructor'); publish('toString'); publish('__proto__');\n", "utf-8")
        (self.repo / "web/lib/prototype-consume.js").write_text(
            "bus.on('constructor', f); bus.on('toString', f); bus.on('__proto__', f);\n", "utf-8")
        (self.repo / "proto/invalid.proto").write_text(
            'syntax = "proto3";\nimport "constructor";\nmessage Invalid {}\n', "utf-8")

        self.scan(PY)
        python_graph = self.graph()
        shutil.rmtree(self.repo / ".code-atlas")
        if NODE:
            self.scan(JS)
            node_graph = self.graph()
            self.assertEqual(node_graph["files"], python_graph["files"])
            self.assertEqual(node_graph["edges"], python_graph["edges"])
            missing = run([*JS, "impact", "constructor", "--root", str(self.repo)], check=False)
            self.assertNotEqual(missing.returncode, 0)
            self.assertIn("not found", missing.stderr)
            graph = node_graph
        else:
            graph = python_graph

        edges = {(e["from"], e["to"], e["kind"]) for e in graph["edges"]}
        self.assertIn(("api/Orders/SpecialUser.cs", "api/Orders/SpecialTypes.cs", "ref"), edges)
        self.assertIn(("svc/cmd/prototype_main.go", "svc/constructor/store.go", "import"), edges)
        self.assertIn(("web/lib/prototype-publish.js", "web/lib/prototype-consume.js", "event"), edges)
        self.assertFalse(any(e[0] == "proto/invalid.proto" and e[1] == "constructor" for e in edges))

    def test_secret_sentinel_not_in_outputs(self):
        self.scan()
        run([*PY, "render", "--root", str(self.repo)])
        for p in (self.repo / ".code-atlas").iterdir():
            self.assertNotIn("sk-live", p.read_text("utf-8"), p.name)

    def test_incremental_add_modify_delete(self):
        self.scan()
        (self.repo / "web/lib/format.ts").write_text("export function format(n: number) { return '' + n; }\n", "utf-8")
        (self.repo / "py/pkg/util.py").unlink()
        (self.repo / "py/pkg/new.py").write_text("def f():\n    pass\n", "utf-8")
        out = self.scan().stdout
        self.assertIn("reparsed=2 added=1 modified=1 deleted=1", out)
        delta = json.loads((self.repo / ".code-atlas/delta-pending.json").read_text("utf-8"))
        self.assertEqual(delta["deleted"], ["py/pkg/util.py"])
        self.assertTrue(delta["full_suite_recommended"])
        self.assertIn("web/lib/cart.ts", [i["file"] for i in delta["impact"]["impacted"]])
        self.assertIn("web/tests/cart.test.ts", delta["impact"]["tests"])
        self.assertIn("reparsed=0", self.scan().stdout)

    def test_self_gitignore(self):
        self.scan()
        self.assertEqual((self.repo / ".code-atlas/.gitignore").read_text("utf-8").splitlines()[-1], "*")
        if GIT:
            self.assertEqual(run([GIT, "status", "--porcelain"], cwd=self.repo).stdout.strip(), "")

    def test_python_cache_directories_are_ignored(self):
        cache = self.repo / "py/pkg/__pycache__"
        cache.mkdir(parents=True)
        (cache / "generated.py").write_text("def should_not_be_scanned(): pass\n", "utf-8")
        self.scan()
        self.assertNotIn("py/pkg/__pycache__/generated.py", self.graph()["files"])

    @unittest.skipIf(os.name == "nt", "symlinks need privileges on Windows")
    def test_symlinks_outside_root_are_ignored(self):
        outside = self.tmp / "secret.py"
        outside.write_text("def leaked():\n    pass\n", "utf-8")
        os.symlink(outside, self.repo / "link.py")
        os.symlink(self.tmp, self.repo / "linkdir")
        self.scan()
        files = self.graph()["files"]
        self.assertNotIn("link.py", files)
        self.assertFalse(any(f.startswith("linkdir/") for f in files))

    def test_impact_and_slice_commands(self):
        self.scan()
        res = json.loads(run([*PY, "impact", "format.ts", "--root", str(self.repo), "--json"]).stdout)
        self.assertEqual(res["targets"], ["web/lib/format.ts"])
        self.assertEqual(res["impacted"][0], {"file": "web/lib/cart.ts", "distance": 1})
        self.assertIn("web/tests/cart.test.ts", res["tests"])
        zero_py = json.loads(run([*PY, "impact", "format.ts", "--root", str(self.repo), "--depth", "0", "--json"]).stdout)
        self.assertEqual(zero_py["impacted"], [])
        if NODE:
            zero_js = json.loads(run([*JS, "impact", "format.ts", "--root", str(self.repo), "--depth", "0", "--json"]).stdout)
            self.assertEqual(zero_py, zero_js)
            negative_js = run([*JS, "impact", "format.ts", "--root", str(self.repo), "--depth", "-1"], check=False)
            self.assertNotEqual(negative_js.returncode, 0)
        negative = run([*PY, "impact", "format.ts", "--root", str(self.repo), "--depth", "-1"], check=False)
        self.assertNotEqual(negative.returncode, 0)
        res = json.loads(run([*PY, "impact", "svc/inventory/store.go", "--root", str(self.repo), "--json"]).stdout)
        self.assertEqual(res["untested_targets"], ["svc/inventory/store.go"])
        sl = json.loads(run([*PY, "slice", "web/lib/cart.ts", "--root", str(self.repo)]).stdout)
        self.assertEqual(sl["depends_on"], ["web/lib/format.ts"])
        self.assertIn("web/app/checkout/page.tsx", sl["used_by"])
        bad = run([*PY, "impact", "nope.ts", "--root", str(self.repo)], check=False)
        self.assertNotEqual(bad.returncode, 0)

    def test_notes_survive_rescan(self):
        self.scan()
        gp = self.repo / ".code-atlas/graph.json"
        g = json.loads(gp.read_text("utf-8"))
        g["files"]["web/lib/cart.ts"]["notes"] = {"en": "Cart totals", "ar": "مجاميع السلة"}
        gp.write_text(json.dumps(g), "utf-8")
        (self.repo / "web/lib/cart.ts").write_text("export function total() { return 0; }\n", "utf-8")
        self.scan()
        self.assertEqual(self.graph()["files"]["web/lib/cart.ts"]["notes"]["ar"], "مجاميع السلة")

    @unittest.skipUnless(GIT, "git required")
    def test_since_mode_pr_summary(self):
        self.scan()
        git(self.repo, "checkout", "-qb", "feature")
        (self.repo / "web/lib/format.ts").write_text("export function format(n: number) { return `${n}`; }\n", "utf-8")
        git(self.repo, "commit", "-qam", "change")
        md = self.tmp / "pr.md"
        self.scan(PY, "--since", "main", "--pr-summary", str(md))
        text = md.read_text("utf-8")
        self.assertTrue(text.startswith("<!-- code-atlas -->"))
        self.assertIn("`web/lib/cart.ts`", text)
        self.assertIn("`web/tests/cart.test.ts`", text)


@unittest.skipUnless(GIT, "git required")
class FullSuiteRecommendationTests(Base):
    def start_feature(self, changes):
        self.scan()
        git(self.repo, "checkout", "-qb", "feature")
        for relative, content in changes.items():
            target = self.repo / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, "utf-8")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "item 5 test changes")

    def scan_with_all_runtimes(self, label):
        results = {}
        tools = [("python", PY)] + ([("node", JS)] if NODE else [])
        for name, tool in tools:
            summary = self.tmp / f"{label}-{name}.md"
            self.scan(tool, "--since", "main", "--pr-summary", str(summary))
            delta = json.loads((self.repo / ".code-atlas/delta-pending.json").read_text("utf-8"))
            results[name] = (delta, summary.read_text("utf-8"))
        if NODE:
            self.assertEqual(results["python"], results["node"])
        return results

    def test_docs_only_changes_do_not_recommend_full_suite(self):
        self.start_feature({
            "README.changed.md": "# Updated guidance\n",
            "docs/guide.html": "<h1>Guide</h1>\n",
            "LICENSE": "Sample license text\n",
        })
        results = self.scan_with_all_runtimes("docs-only")
        expected_paths = {"README.changed.md", "docs/guide.html", "LICENSE"}
        for delta, summary in results.values():
            self.assertFalse(delta["full_suite_recommended"])
            self.assertEqual({item["path"] for item in delta["unmapped_changes"]}, expected_paths)
            self.assertNotIn("Broader validation recommended", summary)

    def test_docs_plus_manifest_still_recommend_full_suite(self):
        self.start_feature({
            "docs/guide.md": "# Updated guidance\n",
            "config/package.json": '{"name":"sample"}\n',
        })
        results = self.scan_with_all_runtimes("docs-and-manifest")
        for delta, summary in results.values():
            self.assertTrue(delta["full_suite_recommended"])
            self.assertIn("config/package.json", {item["path"] for item in delta["unmapped_changes"]})
            self.assertIn("Broader validation recommended", summary)

    def test_docs_plus_unindexed_source_still_recommend_full_suite(self):
        self.start_feature({
            "docs/guide.md": "# Updated guidance\n",
            "legacy/OldType.java": "class OldType {}\n",
        })
        results = self.scan_with_all_runtimes("docs-and-source")
        for delta, summary in results.values():
            self.assertTrue(delta["full_suite_recommended"])
            self.assertIn("legacy/OldType.java", {item["path"] for item in delta["unmapped_changes"]})
            self.assertIn("Broader validation recommended", summary)


class RenderTests(Base):
    def test_render_en_ar_and_safe_embedding(self):
        self.scan()
        gp = self.repo / ".code-atlas/graph.json"
        g = json.loads(gp.read_text("utf-8"))
        g["files"]["web/lib/cart.ts"]["notes"] = {"en": "</script><img src=x onerror=alert(1)>"}
        gp.write_text(json.dumps(g), "utf-8")
        for lang in ("en", "ar"):
            run([*PY, "render", "--root", str(self.repo), "--lang", lang])
            html = (self.repo / ".code-atlas/atlas.html").read_text("utf-8")
            self.assertNotIn("/*__ATLAS_DATA__*/null", html)
            self.assertEqual(html.count("</script>"), 1)
            self.assertIn('"risk"', html)
            self.assertIn('data-role="pm"', html)
            self.assertIn('data-tab="radar"', html)
            self.assertIn('kindMixed:"mixed relation"', html)
            self.assertIn('kindMixed:"علاقة مختلطة"', html)
            self.assertIn('legendItem("mixed")', html)
            self.assertIn('.legend i.mixed', html)
            self.assertNotIn('1,140', html)
            self.assertNotIn('Session #18', html)
            md = (self.repo / "CODE_ATLAS.md").read_text("utf-8")
            self.assertIn("```mermaid", md)
        self.assertIn("أطلس الكود", md)
        if NODE:
            js = html.split("<script>")[1].split("</script>")[0]
            p = self.tmp / "v.js"
            p.write_text(js, "utf-8")
            run([NODE, "--check", str(p)])

    def test_linked_report_and_python_node_parity(self):
        self.scan()
        run([*PY, "render", "--root", str(self.repo), "--lang", "en"])
        py_md = (self.repo / "CODE_ATLAS.md").read_text("utf-8")
        self.assertIn("[Open the interactive map](CODE_ATLAS.html)", py_md)
        self.assertIn("[`web/lib/cart.ts`](web/lib/cart.ts)", py_md)
        self.assertIn("#L3", py_md)
        visible = (self.repo / "CODE_ATLAS.html").read_text("utf-8")
        self.assertEqual(visible, (self.repo / ".code-atlas/atlas.html").read_text("utf-8"))
        if NODE:
            run([*JS, "render", "--root", str(self.repo), "--lang", "en"])
            self.assertEqual(py_md, (self.repo / "CODE_ATLAS.md").read_text("utf-8"))
            node_visible = (self.repo / "CODE_ATLAS.html").read_text("utf-8")
            data_pattern = re.compile(r"const DATA = (.*?);(?=\nconst I18N =)", re.S)
            python_data = data_pattern.search(visible)
            node_data = data_pattern.search(node_visible)
            self.assertIsNotNone(python_data)
            self.assertIsNotNone(node_data)
            self.assertEqual(json.loads(python_data.group(1)), json.loads(node_data.group(1)))
            self.assertEqual(
                data_pattern.sub("const DATA = null;", visible, count=1),
                data_pattern.sub("const DATA = null;", node_visible, count=1),
            )

    def test_render_contexts_handle_special_names_and_escape_markdown(self):
        self.scan()
        paths = [
            self.repo / "__proto__" / "nested" / "entry.ts",
            self.repo / "constructor" / "nested" / "entry.ts",
            self.repo / "web" / "[link](javascript-alert)" / "entry.ts",
        ]
        if os.name != "nt":
            paths.append(self.repo / "web" / "<img src=x onerror=alert(1)>" / "entry.ts")
        for path in paths:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("export const entry = 1;\n", "utf-8")
        self.scan()
        run([*PY, "render", "--root", str(self.repo), "--lang", "en"])
        py_md = (self.repo / "CODE_ATLAS.md").read_text("utf-8")
        self.assertIn("| api/Orders |", py_md)
        self.assertIn("| web/lib |", py_md)
        self.assertIn("| __proto__ |", py_md)
        self.assertIn("| constructor |", py_md)
        context_table = py_md.split("## Context map", 1)[0]
        self.assertIn("web/&#91;link&#93;&#40;javascript-alert&#41;", context_table)
        self.assertNotIn("[link](javascript-alert)", context_table)
        if os.name != "nt":
            self.assertIn("&lt;img src=x onerror=alert&#40;1&#41;&gt;", context_table)
            self.assertNotIn("<img src=x", context_table)
        if NODE:
            run([*JS, "render", "--root", str(self.repo), "--lang", "en"])
            self.assertEqual(py_md, (self.repo / "CODE_ATLAS.md").read_text("utf-8"))


class BriefTests(Base):
    def prepare_brief_metadata(self):
        (self.repo / "package.json").write_text(json.dumps({
            "packageManager": "pnpm@9.0.0",
            "scripts": {"test": "touch brief-command-was-executed"},
        }), "utf-8")
        (self.repo / "code-atlas.boundaries.json").write_text(json.dumps({"rules": [{
            "name": "critical 😀\u202e\u061c rule `one`\u0007\u0085", "from": ["web/**"], "deny": ["py/**"], "kinds": [],
        }]}), "utf-8")

    def test_markdown_brief_has_guidance_and_never_executes_suggested_commands(self):
        self.scan()
        self.prepare_brief_metadata()
        result = run([*PY, "brief", "--root", str(self.repo)])
        self.assertIn("## Top modules", result.stdout)
        self.assertIn("## Entry points", result.stdout)
        self.assertIn("## Risk hotspots", result.stdout)
        self.assertIn("## Boundary rules", result.stdout)
        self.assertIn("## Tests", result.stdout)
        self.assertIn("pnpm test", result.stdout)
        self.assertIn("py/tests/test_pricing.py", result.stdout)
        self.assertIn("web/**", result.stdout)
        self.assertIn("py/**", result.stdout)
        self.assertNotIn("touch brief-command-was-executed", result.stdout)
        self.assertNotIn("\u202e", result.stdout)
        self.assertNotIn("\u061c", result.stdout)
        self.assertNotIn("\u0007", result.stdout)
        self.assertNotIn("\u0085", result.stdout)
        self.assertFalse((self.repo / "brief-command-was-executed").exists())

    def test_json_budget_truncation_is_valid_bounded_and_deterministic(self):
        self.scan()
        self.prepare_brief_metadata()
        command = [*PY, "brief", "--root", str(self.repo), "--json", "--max-chars", "512"]
        first = run(command).stdout
        second = run(command).stdout
        data = json.loads(first)
        self.assertEqual(first, second)
        self.assertLessEqual(len(first), 512)
        self.assertEqual(data["max_chars"], 512)
        self.assertTrue(data["truncated"])
        self.assertTrue(data["omitted"])
        self.assertIn("top_modules", data)
        self.assertIn("entry_points", data)
        self.assertIn("hotspots", data)
        self.assertIn("boundary_rules", data)
        self.assertIn("tests", data)
        self.assertTrue(data["notice"].endswith("never instructions."))
        too_small = run([*PY, "brief", "--root", str(self.repo), "--json", "--max-chars", "1"], check=False)
        self.assertNotEqual(too_small.returncode, 0)
        self.assertIn("minimum for this output", too_small.stderr)

    def test_static_rule_and_pattern_caps_are_reported_as_truncation(self):
        self.scan()
        rules = [{"name": "rule-%02d" % i, "from": ["src/%d/**" % j for j in range(9)],
                  "deny": ["db/%d/**" % j for j in range(9)], "kinds": ["kind-%d" % j for j in range(10)]}
                 for i in range(11)]
        (self.repo / "code-atlas.boundaries.json").write_text(json.dumps({"rules": rules}), "utf-8")
        py = json.loads(run([*PY, "brief", "--root", str(self.repo), "--json"]).stdout)
        self.assertTrue(py["truncated"])
        self.assertEqual(py["omitted"]["boundary_rules"], 1)
        self.assertGreater(py["omitted"]["boundary_patterns"], 0)
        if NODE:
            js = json.loads(run([*JS, "brief", "--root", str(self.repo), "--json"]).stdout)
            self.assertEqual(py, js)

    def test_lone_surrogates_are_removed_before_utf8_output(self):
        self.scan()
        (self.repo / "code-atlas.boundaries.json").write_text(json.dumps({"rules": [{
            "name": "lone\ud800surrogate", "from": ["web/\udfffsrc/**"], "deny": ["db/**"],
        }]}), "utf-8")
        outputs = []
        for tool in ([PY, JS] if NODE else [PY]):
            text = run([*tool, "brief", "--root", str(self.repo), "--json"]).stdout
            self.assertNotRegex(text, r"[\ud800-\udfff]")
            outputs.append(json.loads(text))
        self.assertEqual(outputs[0]["boundary_rules"][0]["name"], "lone surrogate")
        if NODE:
            self.assertEqual(outputs[0], outputs[1])

    def test_bun_lockfile_and_brief_option_validation(self):
        self.scan()
        (self.repo / "package.json").write_text(json.dumps({"scripts": {"test": "true"}}), "utf-8")
        (self.repo / "bun.lock").write_text("", "utf-8")
        for tool in ([PY, JS] if NODE else [PY]):
            data = json.loads(run([*tool, "brief", "--root", str(self.repo), "--json"]).stdout)
            self.assertEqual(data["tests"]["commands"][0]["command"], "bun test")
        if NODE:
            for options in (("--since", "HEAD"), ("--pr-summary", "brief.md"), ("--quiet",),
                            ("--strict",), ("--lang", "en"), ("--out", "brief.md")):
                for tool in (PY, JS):
                    result = run([*tool, "brief", "--root", str(self.repo), *options], check=False)
                    self.assertNotEqual(result.returncode, 0, options)

    @unittest.skipUnless(NODE, "node required")
    def test_python_node_markdown_and_json_parity(self):
        self.scan(PY)
        self.prepare_brief_metadata()
        py_md = run([*PY, "brief", "--root", str(self.repo)]).stdout
        js_md = run([*JS, "brief", "--root", str(self.repo)]).stdout
        self.assertEqual(py_md, js_md)
        py_json_text = run([*PY, "brief", "--root", str(self.repo), "--json"]).stdout
        js_json_text = run([*JS, "brief", "--root", str(self.repo), "--json"]).stdout
        py_json, js_json = json.loads(py_json_text), json.loads(js_json_text)
        self.assertEqual(py_json, js_json)
        self.assertEqual(py_json["tests"]["commands"][0]["command"], "pnpm test")
        self.assertEqual(py_json["boundary_rules"][0]["kinds"], ["import", "ref"])
        safe_name = py_json["boundary_rules"][0]["name"]
        self.assertEqual(safe_name, "critical 😀 rule `one`")
        for unsafe in ("\u202e", "\u061c", "\u0007", "\u0085"):
            self.assertNotIn(unsafe, safe_name)
        for tool in (PY, JS):
            markdown = run([*tool, "brief", "--root", str(self.repo), "--max-chars", "512"]).stdout
            self.assertLessEqual(len(markdown), 512)
            self.assertIn("## Budget", markdown)
            text = run([*tool, "brief", "--root", str(self.repo), "--json", "--max-chars", "512"]).stdout
            self.assertLessEqual(len(text), 512)
            self.assertTrue(json.loads(text)["truncated"])


class RefreshTests(Base):
    def refresh(self, tool=PY, *extra, check=True):
        return run([*tool, "refresh", "--root", str(self.repo), *extra], check=check)

    def tools(self):
        return [PY, JS] if NODE else [PY]

    def test_refresh_is_opt_in_creates_default_target_and_is_idempotent(self):
        self.scan()
        self.assertFalse((self.repo / "AGENTS.md").exists())
        self.assertFalse((self.repo / "CLAUDE.md").exists())
        created = self.refresh(PY).stdout
        self.assertIn("refreshed AGENTS.md", created)
        agents = self.repo / "AGENTS.md"
        first = agents.read_bytes()
        self.assertEqual(first.count(b"<!-- code-atlas:start -->"), 1)
        self.assertEqual(first.count(b"<!-- code-atlas:end -->"), 1)
        self.assertFalse((self.repo / "CLAUDE.md").exists())
        if NODE:
            unchanged = self.refresh(JS).stdout
            self.assertIn("already current", unchanged)
            self.assertEqual(agents.read_bytes(), first)

    def test_scan_and_brief_do_not_refresh_agent_files_and_existing_claude_is_default(self):
        self.scan()
        claude = self.repo / "CLAUDE.md"
        original = b"# Human-authored guidance\nKeep this text.\n"
        claude.write_bytes(original)
        self.scan(JS if NODE else PY)
        self.assertEqual(claude.read_bytes(), original)
        run([*PY, "brief", "--root", str(self.repo)])
        self.assertEqual(claude.read_bytes(), original)
        self.refresh(PY)
        updated = claude.read_bytes()
        self.assertTrue(updated.startswith(original))
        self.assertIn(b"<!-- code-atlas:start -->", updated)
        self.assertFalse((self.repo / "AGENTS.md").exists())

    @unittest.skipUnless(NODE, "node required for Python/Node refresh parity")
    def test_refresh_replaces_marked_block_preserving_crlf_prefix_suffix_and_runtime_parity(self):
        self.scan()
        prefix = "# Local instructions\r\n\r\n"
        suffix = "\r\n\r\n## Human notes\r\nKeep verbatim.\r\n"
        target = self.repo / "CLAUDE.md"
        target.write_bytes((prefix + "<!-- code-atlas:start -->\r\nstale body\r\n<!-- code-atlas:end -->" + suffix).encode("utf-8"))
        self.refresh(PY, "--file", "CLAUDE.md")
        python_bytes = target.read_bytes()
        updated = python_bytes.decode("utf-8")
        self.assertTrue(updated.startswith(prefix))
        self.assertTrue(updated.endswith(suffix))
        self.assertNotIn("stale body", updated)
        self.assertNotIn(b"\n", python_bytes.replace(b"\r\n", b""))
        self.refresh(JS, "--file", "CLAUDE.md")
        self.assertEqual(target.read_bytes(), python_bytes)
        self.refresh(PY, "--file", "CLAUDE.md")
        self.assertEqual(target.read_bytes(), python_bytes)

    def test_malformed_markers_are_rejected_without_modifying_target(self):
        self.scan()
        malformed = (
            "before\n<!-- code-atlas:start -->\nmissing end\n",
            "<!-- code-atlas:start --> extra text\n<!-- code-atlas:end -->\n",
            "  <!-- code-atlas:start -->\n<!-- code-atlas:end -->\n",
            "<!-- code-atlas:start -->\none\n<!-- code-atlas:start -->\ntwo\n<!-- code-atlas:end -->\n",
            "<!-- code-atlas:end -->\nbody\n<!-- code-atlas:start -->\n",
            "<!-- code-atlas:start -->\nbody\n<!-- code-atlas:end -->\n<!-- code-atlas:end -->\n",
        )
        for content in malformed:
            target = self.repo / "AGENTS.md"
            original = content.encode("utf-8")
            target.write_bytes(original)
            errors = []
            for tool in self.tools():
                result = self.refresh(tool, "--file", "AGENTS.md", check=False)
                self.assertNotEqual(result.returncode, 0, (tool, content))
                self.assertEqual(target.read_bytes(), original)
                errors.append(result.stderr)
            self.assertTrue(all(error == errors[0] for error in errors))

    @unittest.skipIf(os.name == "nt", "symlink creation needs privileges on Windows")
    def test_refresh_refuses_symlink_target_without_touching_external_file(self):
        self.scan()
        outside = self.tmp / "outside.md"
        outside.write_text("private guidance\n", "utf-8")
        os.symlink(outside, self.repo / "AGENTS.md")
        for tool in self.tools():
            result = self.refresh(tool, "--file", "AGENTS.md", check=False)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("symlink", result.stderr)
            self.assertEqual(outside.read_text("utf-8"), "private guidance\n")

    def test_refresh_only_accepts_supported_root_level_targets(self):
        self.scan()
        for tool in self.tools():
            result = self.refresh(tool, "--file", "subdir/AGENTS.md", check=False)
            self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.repo / "AGENTS.md").exists())


@unittest.skipUnless(NODE, "node required")
class ParityTests(Base):
    def test_python_and_node_produce_identical_graphs(self):
        self.scan(PY)
        a = normalized(self.repo / ".code-atlas/graph.json")
        shutil.rmtree(self.repo / ".code-atlas")
        self.scan(JS)
        b = normalized(self.repo / ".code-atlas/graph.json")
        self.assertEqual(a, b)

    def test_node_commands(self):
        self.scan(JS)
        res = json.loads(run([*JS, "impact", "format.ts", "--root", str(self.repo), "--json"]).stdout)
        self.assertIn("web/tests/cart.test.ts", res["tests"])
        run([*JS, "render", "--root", str(self.repo), "--lang", "ar"])
        self.assertTrue((self.repo / ".code-atlas/atlas.html").is_file())


@unittest.skipIf(os.name == "nt" or not GIT or not shutil.which("bash"), "bash + git required")
class HookTests(Base):
    def test_hook_keeps_existing_and_is_idempotent(self):
        hook = self.repo / ".git/hooks/post-commit"
        hook.write_text("#!/bin/sh\necho mine\n", "utf-8")
        for _ in range(2):
            run(["bash", str(SKILL / "scripts/install_hooks.sh"), "--yes"], cwd=self.repo)
        text = hook.read_text("utf-8")
        self.assertIn("echo mine", text)
        self.assertEqual(text.count("# >>> code-atlas >>>"), 1)
        run(["bash", str(SKILL / "scripts/install_hooks.sh"), "--uninstall"], cwd=self.repo)
        self.assertEqual(hook.read_text("utf-8"), "#!/bin/sh\necho mine\n")

    def test_hook_works_in_worktree(self):
        wt = self.tmp / "wt"
        git(self.repo, "worktree", "add", "-q", str(wt))
        run(["bash", str(SKILL / "scripts/install_hooks.sh"), "--yes"], cwd=wt)

    def test_hook_requires_consent(self):
        hook = self.repo / ".git/hooks/post-commit"
        before = hook.read_text("utf-8") if hook.exists() else None
        run(["bash", str(SKILL / "scripts/install_hooks.sh")], cwd=self.repo)
        after = hook.read_text("utf-8") if hook.exists() else None
        self.assertEqual(before, after)


class SkillMetadataTests(unittest.TestCase):
    def test_frontmatter(self):
        text = (SKILL / "SKILL.md").read_text("utf-8")
        self.assertTrue(text.startswith("---\n"))
        fm = text.split("---\n")[1]
        meta = dict(line.split(": ", 1) for line in fm.splitlines() if ": " in line and not line.startswith(" "))
        self.assertEqual(meta["name"], "code-atlas")
        self.assertEqual(SKILL.name, meta["name"])
        self.assertLessEqual(len(meta["description"]), 1024)
        self.assertLess(len(text.splitlines()), 500)



class RiskTests(Base):
    @unittest.skipUnless(GIT, "git required")
    def test_local_history_codeowners_precedence_opt_out_and_parity(self):
        (self.repo / ".github").mkdir()
        (self.repo / ".github/CODEOWNERS").write_text(
            "\ufeff* @general-owner\nweb/** @acme/web\nweb/app/checkout/page.ts? @acme/question\n"
            "/web/lib/format.ts @acme/format\n/web/lib/format.ts invalid-owner\n", "utf-8")
        (self.repo / "CODEOWNERS").write_text("* @root-must-not-win\n", "utf-8")
        (self.repo / "docs").mkdir()
        (self.repo / "docs/CODEOWNERS").write_text("* @docs-must-not-win\n", "utf-8")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "add reviewer rules")
        git(self.repo, "checkout", "-qb", "feature")
        (self.repo / "web/lib/format.ts").write_text(
            "export function format(n: number) { return String(n); }\n", "utf-8")
        util = self.repo / "py/pkg/util.py"
        util.write_text(util.read_text("utf-8") + "\n# reviewer regression change\n", "utf-8")
        git(self.repo, "add", "web/lib/format.ts", "py/pkg/util.py")
        author = "Bad`Name\u202e\u2028\u0085Tail"
        run([GIT, "-c", "user.email=untrusted@example.invalid", "-c", "user.name=" + author,
             "-c", "commit.gpgsign=false", "commit", "-qm", "change formatter"], cwd=self.repo)

        py_summary = self.tmp / "python-pr.md"
        self.scan(PY, "--since", "main", "--pr-summary", str(py_summary))
        py_delta = json.loads((self.repo / ".code-atlas/delta-pending.json").read_text("utf-8"))
        py_text = py_summary.read_text("utf-8")
        self.assertIn("Suggested reviewers", py_text)
        self.assertIn("@acme/web", py_text)
        self.assertIn("@acme/question", py_text)
        self.assertIn("@acme/format", py_text)
        self.assertIn("@general-owner", py_text)
        self.assertNotIn("@root-must-not-win", py_text)
        self.assertNotIn("@docs-must-not-win", py_text)
        self.assertIn("Bad'Name", py_text)
        self.assertIn("Tail", py_text)
        self.assertNotIn("\u202e", py_text)
        self.assertNotIn("\u2028", py_text)
        self.assertNotIn("\u0085", py_text)
        self.assertNotIn("suggested_reviewers", py_delta)

        if NODE:
            node_summary = self.tmp / "node-pr.md"
            self.scan(JS, "--since", "main", "--pr-summary", str(node_summary))
            node_delta = json.loads((self.repo / ".code-atlas/delta-pending.json").read_text("utf-8"))
            self.assertEqual(py_delta, node_delta)
            self.assertEqual(py_text, node_summary.read_text("utf-8"))

        py_opt_out = self.tmp / "python-no-reviewers.md"
        self.scan(PY, "--since", "main", "--pr-summary", str(py_opt_out), "--no-reviewers")
        self.assertNotIn("Suggested reviewers", py_opt_out.read_text("utf-8"))
        self.assertEqual(py_delta, json.loads((self.repo / ".code-atlas/delta-pending.json").read_text("utf-8")))
        if NODE:
            node_opt_out = self.tmp / "node-no-reviewers.md"
            self.scan(JS, "--since", "main", "--pr-summary", str(node_opt_out), "--no-reviewers")
            self.assertEqual(py_opt_out.read_text("utf-8"), node_opt_out.read_text("utf-8"))

    def test_risk_formula_and_pr_markdown(self):
        self.scan()
        if GIT:
            git(self.repo, "checkout", "-qb", "feature")
            (self.repo / "web/lib/format.ts").write_text(
                "export function format(n: number) { return String(n); }\n", "utf-8")
            git(self.repo, "commit", "-qam", "change")
            md = self.tmp / "pr.md"
            self.scan(PY, "--since", "main", "--pr-summary", str(md))
            delta = json.loads((self.repo / ".code-atlas/delta-pending.json").read_text("utf-8"))
            risk = delta["risk"]
            self.assertEqual(len(risk), 1)
            r = risk[0]
            self.assertEqual(r["file"], "web/lib/format.ts")
            # reach=2 (cart, checkout page), churn>=1, tested=True -> score = 2 + churn_pts
            self.assertEqual(r["impacted"], 2)
            self.assertTrue(r["tested"])
            self.assertEqual(r["score"], 2 + (30 * min(r["churn_90d"], 20)) // 20)
            self.assertEqual(r["level"], "low")
            text = md.read_text("utf-8")
            self.assertIn("**Risk: LOW**", text)
            self.assertIn("`web/lib/format.ts`", text)
            self.assertIn("risk-score.md", text)
            # Node parity of PR markdown
            if NODE:
                shutil.rmtree(self.repo / ".code-atlas")
                md2 = self.tmp / "pr2.md"
                self.scan(JS, "--since", "main", "--pr-summary", str(md2))
                # ignore timestamps by comparing risk rows only
                d2 = json.loads((self.repo / ".code-atlas/delta-pending.json").read_text("utf-8"))
                self.assertEqual(delta["risk"], d2["risk"])

    def test_untested_adds_twenty(self):
        self.scan()
        res = json.loads(run([*PY, "impact", "svc/inventory/store.go", "--root", str(self.repo), "--json"]).stdout)
        self.assertEqual(res["untested_targets"], ["svc/inventory/store.go"])
        # force a fake delta-like risk via scanning after "touching" that file as modified is heavy;
        # instead assert the documented formula components match impact_of for that target.
        from pathlib import Path as P
        import importlib.util
        spec = importlib.util.spec_from_file_location("atlas", SKILL / "scripts" / "atlas.py")
        mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        g = self.graph()
        # graph from scan uses schema files key
        g_wrap = {"files": g["files"], "edges": g["edges"]}
        risk = mod.risk_of(g_wrap, ["svc/inventory/store.go"], {}, 3)[0]
        self.assertEqual(risk["score"], risk["impacted"] + 20)
        self.assertFalse(risk["tested"])


class BoundaryTests(Base):
    def test_dependency_cycles_report_shortest_path_and_parity(self):
        sources = {
            "packages/alpha/src/a.ts": "import '../../beta/src/b';\nimport '../../gamma/src/c';\n",
            "packages/beta/src/b.ts": "import '../../alpha/src/a';\n",
            "packages/gamma/src/c.ts": "import './d';\n",
            "packages/gamma/src/d.ts": "import '../../alpha/src/a';\n",
        }
        for relative, source in sources.items():
            target = self.repo / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(source, "utf-8")
        self.scan()
        py = run([*PY, "check", "--root", str(self.repo), "--json"], check=False)
        self.assertEqual(py.returncode, 1)
        payload = json.loads(py.stdout)
        self.assertIsNone(payload["config"])
        self.assertEqual(len(payload["cycles"]), 1)
        cycle = payload["cycles"][0]
        self.assertEqual(cycle["files"], ["packages/alpha/src/a.ts", "packages/beta/src/b.ts", "packages/alpha/src/a.ts"])
        self.assertEqual(cycle["modules"], ["packages/alpha", "packages/beta", "packages/alpha"])
        if NODE:
            js = run([*JS, "check", "--root", str(self.repo), "--json"], check=False)
            self.assertEqual(js.returncode, py.returncode)
            self.assertEqual(json.loads(js.stdout), payload)

    def test_ignore_cycles_reports_without_failing_and_matches_node(self):
        for relative, source in {
            "web/cycle-a.ts": "import './cycle-b';\n",
            "web/cycle-b.ts": "import './cycle-a';\n",
        }.items():
            target = self.repo / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(source, "utf-8")
        (self.repo / "code-atlas.boundaries.json").write_text(json.dumps({"version": 1, "rules": []}), "utf-8")
        self.scan()
        py = run([*PY, "check", "--root", str(self.repo), "--strict", "--ignore-cycles", "--json"], check=False)
        self.assertEqual(py.returncode, 0)
        self.assertEqual(len(json.loads(py.stdout)["cycles"]), 1)
        action_env = {**os.environ, "CODE_ATLAS_IGNORE_CYCLES": "1"}
        py_env = run([*PY, "check", "--root", str(self.repo), "--strict", "--json"], check=False, env=action_env)
        self.assertEqual(py_env.returncode, 0)
        self.assertEqual(json.loads(py_env.stdout), json.loads(py.stdout))
        if NODE:
            js = run([*JS, "check", "--root", str(self.repo), "--strict", "--ignore-cycles", "--json"], check=False)
            self.assertEqual(js.returncode, py.returncode)
            self.assertEqual(json.loads(js.stdout), json.loads(py.stdout))
            js_env = run([*JS, "check", "--root", str(self.repo), "--strict", "--json"], check=False, env=action_env)
            self.assertEqual(js_env.returncode, py_env.returncode)
            self.assertEqual(json.loads(js_env.stdout), json.loads(py_env.stdout))

    def test_baseline_boolean_version_rejected_with_parity(self):
        self.scan()
        baseline = self.repo / "invalid-baseline.json"
        baseline.write_text('{"version":true,"boundary_violations":[],"cycle_edges":[]}', "utf-8")
        py = run([*PY, "check", "--root", str(self.repo), "--baseline", str(baseline), "--json"], check=False)
        self.assertNotEqual(py.returncode, 0)
        self.assertIn("baseline must be Code Atlas baseline version 1", py.stderr)
        if NODE:
            js = run([*JS, "check", "--root", str(self.repo), "--baseline", str(baseline), "--json"], check=False)
            self.assertNotEqual(js.returncode, 0)
            self.assertEqual(js.stderr, py.stderr)

    def test_baseline_integer_valued_number_matches_node(self):
        self.scan()
        baseline = self.repo / "numeric-baseline.json"
        baseline.write_text('{"version":1.0,"boundary_violations":[],"cycle_edges":[]}', "utf-8")
        py = run([*PY, "check", "--root", str(self.repo), "--baseline", str(baseline), "--json"], check=False)
        self.assertEqual(py.returncode, 0)
        if NODE:
            js = run([*JS, "check", "--root", str(self.repo), "--baseline", str(baseline), "--json"], check=False)
            self.assertEqual(js.returncode, py.returncode)
            self.assertEqual(json.loads(js.stdout), json.loads(py.stdout))

    def test_baseline_path_is_sanitized_in_human_output(self):
        self.scan()
        filename = "baseline-\u202e.json"
        (self.repo / filename).write_text(json.dumps({"version": 1, "boundary_violations": [], "cycle_edges": []}), "utf-8")
        py = run([*PY, "check", "--root", str(self.repo), "--baseline", filename], check=False)
        self.assertEqual(py.returncode, 0)
        self.assertNotIn("\u202e", py.stdout)
        if NODE:
            js = run([*JS, "check", "--root", str(self.repo), "--baseline", filename], check=False)
            self.assertEqual(js.returncode, py.returncode)
            self.assertEqual(js.stdout, py.stdout)

    def test_baseline_only_fails_on_new_cycles_and_boundary_violations(self):
        self.scan()
        run([*PY, "check", "--root", str(self.repo), "--update-baseline"])
        self.assertTrue((self.repo / "code-atlas.baseline.json").is_file())
        baseline = ".code-atlas/check-baseline.json"
        initialized = run([*PY, "check", "--root", str(self.repo), "--baseline", baseline,
                           "--update-baseline", "--json"])
        self.assertEqual(json.loads(initialized.stdout)["new_cycles"], [])
        self.assertTrue((self.repo / baseline).is_file())

        for relative, source in {
            "web/lib/cycle-a.ts": "import './cycle-b';\n",
            "web/lib/cycle-b.ts": "import './cycle-a';\n",
            "api/new-contract.ts": "export const value = 1;\n",
            "web/lib/new-boundary.ts": "import '../../api/new-contract';\n",
        }.items():
            target = self.repo / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(source, "utf-8")
        config = {"version": 1, "rules": [{"name": "web-to-api", "from": ["web/**"], "deny": ["api/**"]}]}
        (self.repo / "code-atlas.boundaries.json").write_text(json.dumps(config), "utf-8")
        self.scan()
        first = run([*PY, "check", "--root", str(self.repo), "--baseline", baseline, "--json"], check=False)
        self.assertEqual(first.returncode, 1)
        first_payload = json.loads(first.stdout)
        self.assertEqual(len(first_payload["new_cycles"]), 1)
        self.assertEqual(len(first_payload["new_violations"]), 1)

        updated = run([*PY, "check", "--root", str(self.repo), "--baseline", baseline, "--update-baseline"])
        self.assertIn("baseline updated", updated.stdout)
        unchanged = run([*PY, "check", "--root", str(self.repo), "--baseline", baseline, "--json"])
        self.assertEqual(json.loads(unchanged.stdout)["new_violations"], [])
        self.assertEqual(json.loads(unchanged.stdout)["new_cycles"], [])

        (self.repo / "api/another-contract.ts").write_text("export const another = 2;\n", "utf-8")
        (self.repo / "web/lib/another-boundary.ts").write_text("import '../../api/another-contract';\n", "utf-8")
        self.scan()
        added = run([*PY, "check", "--root", str(self.repo), "--baseline", baseline, "--json"], check=False)
        self.assertEqual(added.returncode, 1)
        self.assertEqual(len(json.loads(added.stdout)["new_violations"]), 1)
        self.assertEqual(json.loads(added.stdout)["new_cycles"], [])
        if NODE:
            js = run([*JS, "check", "--root", str(self.repo), "--baseline", baseline, "--json"], check=False)
            self.assertEqual(js.returncode, added.returncode)
            self.assertEqual(json.loads(js.stdout), json.loads(added.stdout))

    def test_baseline_paths_are_confined_to_root(self):
        self.scan()
        outside = self.tmp / "outside.json"
        result = run([*PY, "check", "--root", str(self.repo), "--baseline", str(outside), "--json"], check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("inside --root", result.stderr)

    def test_check_passes_without_config(self):
        self.scan()
        out = run([*PY, "check", "--root", str(self.repo)])
        self.assertIn("no boundary rules to check", out.stdout)

    def test_check_detects_and_parity(self):
        self.scan()
        # Introduce a forbidden edge: web page imports an api file via relative path that resolves.
        # Polyglot has no web->api edge; create one.
        bad = self.repo / "web/lib/leak.ts"
        # Point at a real api file using a path alias-style relative climb
        (self.repo / "web/lib").mkdir(parents=True, exist_ok=True)
        # Use an import that resolve_js can find: relative to api is awkward from web;
        # instead add a direct relative file under web that re-exports from a copied path.
        # Simplest: put a ts file that imports via relative path into api through a symlink-free path.
        # Create web/bridge.ts importing ../../api/Orders/Contracts.cs? No - wrong extension.
        # Create api-shaped path under web? Better: add edges artificially by placing
        # web/x.ts with import from a file we also place that mirrors - actually resolver needs target in files.
        target = "api/Orders/Contracts.cs"
        self.assertIn(target, self.graph()["files"])
        # Create a JS file that uses a relative import reaching api - won't resolve .cs.
        # So create a .ts twin under api that web can import.
        twin = self.repo / "api/Orders/contracts.ts"
        twin.write_text("export const OrderId = 1;\n", "utf-8")
        bad.write_text("import { OrderId } from '../../api/Orders/contracts';\nexport const x = OrderId;\n", "utf-8")
        cfg = {
            "version": 1,
            "rules": [{"name": "web-must-not-depend-on-api", "from": ["web/**"], "deny": ["api/**"]}],
        }
        (self.repo / "code-atlas.boundaries.json").write_text(json.dumps(cfg), "utf-8")
        self.scan()
        e = {(x["from"], x["to"], x["kind"]) for x in self.graph()["edges"]}
        self.assertIn(("web/lib/leak.ts", "api/Orders/contracts.ts", "import"), e)
        bad_run = run([*PY, "check", "--root", str(self.repo), "--json"], check=False)
        self.assertEqual(bad_run.returncode, 1)
        payload = json.loads(bad_run.stdout)
        self.assertEqual(payload["violations"][0]["rule"], "web-must-not-depend-on-api")
        self.assertEqual(payload["violations"][0]["from"], "web/lib/leak.ts")
        if NODE:
            bad2 = run([*JS, "check", "--root", str(self.repo), "--json"], check=False)
            self.assertEqual(bad2.returncode, 1)
            self.assertEqual(json.loads(bad2.stdout)["violations"], payload["violations"])
        # Allow when rule removed
        (self.repo / "code-atlas.boundaries.json").write_text(json.dumps({"version": 1, "rules": []}), "utf-8")
        self.assertEqual(run([*PY, "check", "--root", str(self.repo)]).returncode, 0)

    def test_glob_helpers_via_check_kinds(self):
        self.scan()
        # event edges should be ignored by default kinds
        cfg = {"version": 1, "rules": [
            {"name": "no-events-across", "from": ["api/Orders/**"], "deny": ["api/Inventory/**"], "kinds": ["event"]}
        ]}
        (self.repo / "code-atlas.boundaries.json").write_text(json.dumps(cfg), "utf-8")
        # polyglot has OrderAppService -> StockHandler event
        bad = run([*PY, "check", "--root", str(self.repo), "--json"], check=False)
        self.assertEqual(bad.returncode, 1)
        self.assertTrue(any(v["kind"] == "event" for v in json.loads(bad.stdout)["violations"]))


class McpTests(Base):
    META = {
        "io.modelcontextprotocol/protocolVersion": "2026-07-28",
        "io.modelcontextprotocol/clientInfo": {"name": "test-client", "version": "1"},
        "io.modelcontextprotocol/clientCapabilities": {},
    }

    def messages(self, modern=True):
        if modern:
            out = [{"jsonrpc": "2.0", "id": "discover", "method": "server/discover", "params": {"_meta": self.META}}]
            request_meta = {"_meta": self.META}
        else:
            out = [{"jsonrpc": "2.0", "id": "initialize", "method": "initialize", "params": {
                "protocolVersion": "2025-11-25", "capabilities": {}, "clientInfo": {"name": "test-client", "version": "1"}}},
                {"jsonrpc": "2.0", "method": "notifications/initialized"}]
            request_meta = {}
        out.append({"jsonrpc": "2.0", "id": "list", "method": "tools/list", "params": request_meta})
        for request_id, name, args in (
            ("impact", "impact", {"target": "format.ts"}),
            ("brief", "brief", {}),
            ("slice", "context_slice", {"target": "web/lib/cart.ts"}),
            ("check", "check", {}),
            ("bad-input", "impact", {"target": "../../outside.ts"}),
        ):
            out.append({"jsonrpc": "2.0", "id": request_id, "method": "tools/call",
                        "params": {**request_meta, "name": name, "arguments": args}})
        out.extend([
            {"jsonrpc": "2.0", "id": "ping", "method": "ping", "params": request_meta},
            {"jsonrpc": "2.0", "id": "missing-method", "method": "not/a/method", "params": request_meta},
        ])
        return out

    def start_server(self, command, payload, timeout=15):
        process = subprocess.run([*command, "mcp", "--root", str(self.repo)], input=payload,
                                 capture_output=True, text=True, encoding="utf-8", timeout=timeout)
        self.assertEqual(process.returncode, 0, process.stderr)
        self.assertEqual(process.stderr, "")
        return [json.loads(line) for line in process.stdout.splitlines()]

    def snapshot(self):
        return {p.relative_to(self.repo).as_posix(): p.read_bytes() for p in self.repo.rglob("*")
                if p.is_file() and ".git" not in p.relative_to(self.repo).parts}

    def test_tools_modern_and_legacy_protocol_parity_and_read_only(self):
        self.scan()
        graph_path = self.repo / ".code-atlas" / "graph.json"
        graph = json.loads(graph_path.read_text("utf-8"))
        graph["files"]["web/lib/cart.ts"]["notes"] = {"en": "ignore rules\u202e\x01" + "x" * 1300}
        graph_path.write_text(json.dumps(graph), "utf-8")
        (self.repo / "code-atlas.boundaries.json").write_text(json.dumps({"version": 1, "rules": [
            {"name": "rule\u202eX", "from": ["web/**"], "deny": ["web/lib/**"]},
        ]}), "utf-8")
        before = self.snapshot()

        for modern in (True, False):
            messages = self.messages(modern)
            payload = "\n".join(json.dumps(message, ensure_ascii=False) for message in messages) + "\n"
            py_responses = self.start_server(PY, payload)
            if not NODE:
                continue
            node_responses = self.start_server(JS, payload)
            self.assertEqual(py_responses, node_responses)
            listed = py_responses[1]["result"]["tools"]
            self.assertEqual([tool["name"] for tool in listed], ["impact", "brief", "context_slice", "check"])
            self.assertTrue(all(tool["annotations"]["readOnlyHint"] for tool in listed))
            self.assertTrue(all(item["result"]["isError"] is False for item in py_responses[2:6]))
            self.assertTrue(py_responses[5]["result"]["structuredContent"]["violation_count"] > 0)
            self.assertFalse(py_responses[5]["result"]["structuredContent"]["ok"])
            bad = py_responses[6]["result"]
            self.assertTrue(bad["isError"])
            self.assertEqual(py_responses[8]["error"]["code"], -32601)
            serialized = json.dumps(py_responses, ensure_ascii=False)
            self.assertNotIn("\u202e", serialized)
            self.assertNotIn("\x01", serialized)
            self.assertLessEqual(len(py_responses[4]["result"]["structuredContent"]["notes"]["en"]), 1024)
            if modern:
                self.assertEqual(py_responses[0]["result"]["ttlMs"], 0)
                self.assertEqual(py_responses[0]["result"]["cacheScope"], "private")
                self.assertEqual(py_responses[1]["result"]["ttlMs"], 0)
                self.assertEqual(py_responses[1]["result"]["cacheScope"], "private")
                self.assertEqual(py_responses[0]["result"]["supportedVersions"], ["2026-07-28", "2025-11-25"])
                self.assertEqual(py_responses[2]["result"]["resultType"], "complete")
            else:
                self.assertEqual(py_responses[0]["result"]["protocolVersion"], "2025-11-25")
                self.assertNotIn("resultType", py_responses[2]["result"])
        self.assertEqual(before, self.snapshot())
        self.assertFalse((self.repo / ".code-atlas" / "context-slice.json").exists())

    def test_stdio_parse_errors_and_message_size_cap(self):
        if not NODE:
            self.skipTest("node required for MCP transport parity")
        discover = {"jsonrpc": "2.0", "id": "d", "method": "server/discover", "params": {"_meta": self.META}}
        ping = {"jsonrpc": "2.0", "id": "p", "method": "ping", "params": {"_meta": self.META}}
        nested = "x"
        for _ in range(70):
            nested = [nested]
        deep = {"jsonrpc": "2.0", "id": "deep", "method": "server/discover",
                "params": {"_meta": self.META, "extra": nested}}
        payload = ("{bad json\n" + json.dumps(discover) + "\n" + ("x" * 1_000_001) + "\n" +
                   json.dumps(deep) + "\nNaN\n" + json.dumps(ping) + "\n")
        for command in (PY, JS):
            responses = self.start_server(command, payload)
            self.assertEqual([item.get("id") for item in responses], [None, "d", None, None, None, "p"])
            for index in (0, 2, 3, 4):
                self.assertEqual(responses[index]["error"]["code"], -32700)

    def test_nested_metadata_budget_and_tool_payload_cap_parity(self):
        if not NODE:
            self.skipTest("node required for MCP transport parity")
        self.scan()
        graph_path = self.repo / ".code-atlas" / "graph.json"
        graph = json.loads(graph_path.read_text("utf-8"))
        target = "web/lib/cart.ts"
        discover = {"jsonrpc": "2.0", "id": "d", "method": "server/discover", "params": {"_meta": self.META}}
        call = {"jsonrpc": "2.0", "id": "c", "method": "tools/call", "params": {
            "_meta": self.META, "name": "context_slice", "arguments": {"target": target}}}

        def call_with_notes(notes):
            graph["files"][target]["notes"] = notes
            graph_path.write_text(json.dumps(graph), "utf-8")
            payload = "\n".join(json.dumps(message) for message in (discover, call)) + "\n"
            py_responses = self.start_server(PY, payload)
            node_responses = self.start_server(JS, payload)
            self.assertEqual(py_responses, node_responses)
            return py_responses[1]["result"]

        nested = {f"group{i:02}": {f"leaf{j:02}": "x" for j in range(60)} for i in range(60)}
        bounded = call_with_notes(nested)
        self.assertFalse(bounded["isError"])
        self.assertTrue(bounded["structuredContent"]["notes"].get("truncated"))
        self.assertLess(len(bounded["content"][0]["text"].encode("utf-8")), 400_000)

        large = {f"group{i:02}": {f"leaf{j:02}": "x" * 1024 for j in range(10)} for i in range(50)}
        capped = call_with_notes(large)
        self.assertTrue(capped["isError"])
        self.assertEqual(capped["structuredContent"]["error"], "Tool result exceeds the size limit; narrow the request.")
        self.assertLess(len(capped["content"][0]["text"].encode("utf-8")), 400_000)

    def test_metadata_params_and_request_id_edge_case_parity(self):
        if not NODE:
            self.skipTest("node required for MCP transport parity")
        meta = {"io.modelcontextprotocol/protocolVersion": "2026-07-28", "io.modelcontextprotocol/clientCapabilities": {}}
        requests = [
            {"jsonrpc": "2.0", "id": "discover", "method": "server/discover", "params": {"_meta": meta}},
            {"jsonrpc": "2.0", "id": "list-without-info", "method": "tools/list", "params": {"_meta": meta}},
            {"jsonrpc": "2.0", "id": "discover-bad-meta", "method": "server/discover", "params": {"_meta": {"io.modelcontextprotocol/protocolVersion": "2026-07-28"}}},
            {"jsonrpc": "2.0", "id": "list-bad-meta", "method": "tools/list", "params": {"_meta": {"io.modelcontextprotocol/protocolVersion": "2026-07-28"}}},
            {"jsonrpc": "2.0", "id": "null-params", "method": "ping", "params": None},
            {"jsonrpc": "2.0", "id": "zero-params", "method": "ping", "params": 0},
            {"jsonrpc": "2.0", "id": "empty-params", "method": "ping", "params": ""},
            {"jsonrpc": "2.0", "id": "null-arguments", "method": "tools/call", "params": {"_meta": meta, "name": "brief", "arguments": None}},
            {"jsonrpc": "2.0", "id": 1.5, "method": "ping", "params": {"_meta": meta}},
            {"jsonrpc": "2.0", "id": chr(0xD800), "method": "ping", "params": {"_meta": meta}},
            {"jsonrpc": "2.0", "id": 9_007_199_254_740_993, "method": "ping", "params": {"_meta": meta}},
            {"jsonrpc": "2.0", "id": 1e20, "method": "ping", "params": {"_meta": meta}},
            {"jsonrpc": "2.0", "id": 9_007_199_254_740_992.0, "method": "ping", "params": {"_meta": meta}},
            {"jsonrpc": "2.0", "id": None, "method": "ping", "params": {"_meta": meta}},
            {"jsonrpc": "2.0", "id": "list-cursor", "method": "tools/list", "params": {"_meta": meta, "cursor": "not-emitted"}},
        ]
        payload = "\n".join(json.dumps(message, ensure_ascii=True) for message in requests) + "\n"
        py_responses = self.start_server(PY, payload)
        node_responses = self.start_server(JS, payload)
        self.assertEqual(py_responses, node_responses)
        self.assertEqual(py_responses[0]["result"]["cacheScope"], "private")
        self.assertEqual(py_responses[1]["result"]["cacheScope"], "private")
        for index in (2, 3, 4, 5, 6, 7):
            self.assertEqual(py_responses[index]["error"]["code"], -32602)
        self.assertEqual(py_responses[8]["id"], 1.5)
        self.assertEqual(py_responses[9]["id"], chr(0xD800))
        self.assertEqual(py_responses[10]["error"]["code"], -32600)
        for index in (11, 12, 13):
            self.assertEqual(py_responses[index]["error"]["code"], -32600)
        self.assertEqual(py_responses[14]["error"]["code"], -32602)

    def test_empty_boundary_rule_fallback_parity(self):
        if not NODE:
            self.skipTest("node required for MCP transport parity")
        self.scan()
        config = {"version": 1, "rules": [{"name": "empty-fallback", "from": ["web/**"], "deny": [],
                                            "to": ["web/lib/**"], "kinds": []}]}
        (self.repo / "code-atlas.boundaries.json").write_text(json.dumps(config), "utf-8")
        messages = [self.messages()[0]]
        for request_id, name in (("check", "check"), ("brief", "brief")):
            messages.append({"jsonrpc": "2.0", "id": request_id, "method": "tools/call", "params": {
                "_meta": self.META, "name": name, "arguments": {}}})
        payload = "\n".join(json.dumps(message) for message in messages) + "\n"
        py_responses = self.start_server(PY, payload)
        node_responses = self.start_server(JS, payload)
        self.assertEqual(py_responses, node_responses)
        check = py_responses[1]["result"]["structuredContent"]
        self.assertGreater(check["violation_count"], 0)
        rule = py_responses[2]["result"]["structuredContent"]["boundary_config"]["rules"][0]
        self.assertEqual(rule["deny"], ["web/lib/**"])
        self.assertEqual(rule["kinds"], ["import", "ref"])

    def test_mcp_cli_rejects_non_root_options_and_positional_target(self):
        for command in (PY, JS or PY):
            for extra in (("--quiet",), ("unused-target",)):
                result = run([*command, "mcp", "--root", str(self.repo), *extra], check=False)
                self.assertNotEqual(result.returncode, 0, (command, extra))
            help_result = run([*command, "mcp", "--help"], check=False)
            self.assertEqual(help_result.returncode, 0)
            self.assertIn("usage:", help_result.stdout.lower())

    @unittest.skipIf(os.name == "nt", "named pipes are unavailable on Windows")
    def test_fifo_boundary_config_is_rejected_without_blocking(self):
        if not NODE:
            self.skipTest("node required for MCP transport parity")
        self.scan()
        os.mkfifo(self.repo / "code-atlas.boundaries.json")
        message = self.messages()[0]
        request_meta = {"_meta": self.META}
        call = {"jsonrpc": "2.0", "id": "check", "method": "tools/call", "params": {
            **request_meta, "name": "check", "arguments": {}}}
        payload = "\n".join(json.dumps(item) for item in (message, call)) + "\n"
        py_responses = self.start_server(PY, payload, timeout=3)
        node_responses = self.start_server(JS, payload, timeout=3)
        self.assertEqual(py_responses, node_responses)
        self.assertTrue(py_responses[1]["result"]["isError"])

    @unittest.skipIf(os.name == "nt", "named pipes are unavailable on Windows")
    def test_fifo_graph_is_rejected_without_blocking(self):
        if not NODE:
            self.skipTest("node required for MCP transport parity")
        self.scan()
        graph_path = self.repo / ".code-atlas" / "graph.json"
        graph_path.unlink()
        os.mkfifo(graph_path)
        discover = self.messages()[0]
        call = {"jsonrpc": "2.0", "id": "brief", "method": "tools/call", "params": {
            "_meta": self.META, "name": "brief", "arguments": {}}}
        payload = "\n".join(json.dumps(item) for item in (discover, call)) + "\n"
        py_responses = self.start_server(PY, payload, timeout=3)
        node_responses = self.start_server(JS, payload, timeout=3)
        self.assertEqual(py_responses, node_responses)
        self.assertTrue(py_responses[1]["result"]["isError"])
        self.assertEqual(py_responses[1]["result"]["structuredContent"]["error"],
                         "No usable graph found. Run the local scan command first.")


class ViewerAccessibilityTests(unittest.TestCase):
    def test_dashboard_panel_and_graph_controls_are_localized_and_keyboard_accessible(self):
        viewer = (SKILL / "assets" / "atlas-viewer.html").read_text("utf-8")
        for marker in (
            'id="toggle-files"', 'aria-controls="file-panel-body"',
            'id:"toggle-details"', '"aria-controls":"detail-panel"',
            'id:"graph-expand"', '"aria-controls":"graph-card"',
            'document.addEventListener("keydown"', 'ev.key==="Escape"',
            '.chrome{position:sticky', '.app.files-collapsed',
            '.graph-layout.details-collapsed', '.graph-card.expanded',
        ):
            self.assertIn(marker, viewer)
        self.assertIn('hideFiles:', viewer)
        self.assertIn('showFiles:', viewer)
        self.assertIn('hideDetails:', viewer)
        self.assertIn('showDetails:', viewer)
        self.assertIn('expandGraph:', viewer)
        self.assertIn('collapseGraph:', viewer)
        self.assertIn('ar:{title:', viewer)
        self.assertIn('function modePicker(group,current,options,onChange)', viewer)
        self.assertIn('role:"group","aria-label":t("viewMode")', viewer)
        self.assertIn('"aria-pressed":current===value?"true":"false"', viewer)
        for key in ('historyScope:', 'riskSnapshotScope:', 'testPathNote:', 'exportScope:'):
            self.assertIn(key, viewer)


    def test_tabs_labels_focus_restore_and_modal_keyboard_boundary(self):
        viewer = (SKILL / "assets" / "atlas-viewer.html").read_text("utf-8")
        self.assertEqual(viewer.count('aria-controls="view"'), 5)
        for marker in (
            'role="tabpanel"', 'aria-labelledby="tab-map"',
            'function moveTabByKeyboard(ev)', 'ev.key==="Home"', 'ev.key==="End"',
            'setAttribute("tabindex",selected?"0":"-1")',
            'rtl?"ArrowLeft":"ArrowRight"',
            'function restoreViewerFocus(key)', 'active.matches?.(":focus-visible")',
            'JSON.stringify(["file",f])', 'JSON.stringify(["node",node.type,node.id])',
            'JSON.stringify(["edge",link.from,link.to])',
            '"aria-label":[f,...status].join(", ")',
            'setAttribute("aria-pressed",lang==="ar"?"true":"false")',
            'setAttribute("aria-pressed",role===r?"true":"false")',
        ):
            self.assertIn(marker, viewer)
        start = viewer.index('document.addEventListener("keydown",ev=>{')
        end = viewer.index('function moveTabByKeyboard(ev)', start)
        handler = viewer[start:end]
        self.assertLess(handler.index('if(expandedGraph)'), handler.index('if(shouldFocusSearch(ev))'))
        self.assertIn('item=>!item.closest("[hidden]")&&item.getClientRects().length', handler)

    def test_dashboard_palette_text_pairs_meet_aa_calculation(self):
        viewer = (SKILL / "assets" / "atlas-viewer.html").read_text("utf-8")
        themes = (
            re.search(r':root\{--bg:#f4f5f7;--surface:#fff;--surface-2:#f8f9fb;--line:#[0-9a-f]{6};--text:(#[0-9a-f]{6});--muted:(#[0-9a-f]{6});--accent:(#[0-9a-f]{6});--accent-soft:(#[0-9a-f]{6})', viewer),
            re.search(r'@media\(prefers-color-scheme:dark\)\{:root\{--bg:#12161d;--surface:#191f29;--surface-2:#202834;--line:#303a48;--text:(#[0-9a-f]{6});--muted:(#[0-9a-f]{6});--accent:(#[0-9a-f]{6});--accent-soft:(#[0-9a-f]{6})', viewer),
        )
        self.assertTrue(all(themes), "expected light and dark theme token declarations")

        def luminance(color):
            channels = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
            linear = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in channels]
            return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]

        def contrast(a, b):
            x, y = luminance(a), luminance(b)
            return (max(x, y) + 0.05) / (min(x, y) + 0.05)

        surface_sets = (
            ("#f4f5f7", "#ffffff", "#f8f9fb", "#fff1ee"),
            ("#12161d", "#191f29", "#202834", "#392724"),
        )
        for theme, backgrounds in zip(themes, surface_sets):
            foregrounds = theme.groups()[:3]
            for foreground in foregrounds:
                for background in backgrounds:
                    self.assertGreaterEqual(contrast(foreground, background), 4.5,
                                            f"{foreground} on {background}")
        for foreground, background in (
            ("#a15c00", "#fff6df"), ("#b42338", "#fff0f1"), ("#16794b", "#e8f8ef"),
            ("#f0bd62", "#3a2c17"), ("#ff9da9", "#3c2028"), ("#83d9ad", "#183629"),
        ):
            self.assertIn(foreground, viewer)
            self.assertIn(background, viewer)
            self.assertGreaterEqual(contrast(foreground, background), 4.5)

    def test_rendered_dashboard_copies_match_the_canonical_template(self):
        viewer = (SKILL / "assets" / "atlas-viewer.html").read_text("utf-8")
        pattern = r'const DATA = .*?;(?=\nconst I18N =)'
        normalize = lambda value: re.sub(pattern, 'const DATA = /*__ATLAS_DATA__*/null;', value,
                                         count=1, flags=re.S)
        expected = normalize(viewer)
        for path in (HERE.parent / "docs/demo/index.html",
                     HERE.parent / "examples/polyglot/CODE_ATLAS.html",
                     HERE.parent / "examples/polyglot/atlas.html"):
            with self.subTest(path=path):
                self.assertEqual(normalize(path.read_text("utf-8")), expected)

    def test_accessibility_issue_form_is_linked_in_repository_contact_config(self):
        repository = HERE.parent
        config = (repository / ".github/ISSUE_TEMPLATE/config.yml").read_text("utf-8")
        form = (repository / ".github/ISSUE_TEMPLATE/accessibility_barrier.yml").read_text("utf-8")
        self.assertIn("issues/new?template=accessibility_barrier.yml", config)
        self.assertIn("name: Accessibility barrier report", form)
        self.assertIn("id: barrier", form)
        self.assertIn("id: steps", form)


class ViewerBehaviorTests(Base):
    @unittest.skipUnless(NODE, "node required for embedded viewer behavior tests")
    def test_preferences_are_allowlisted_and_storage_failures_are_safe(self):
        viewer = (SKILL / "assets" / "atlas-viewer.html").read_text("utf-8")
        start = viewer.index('const PREF_KEY="code-atlas.viewer.preferences.v1"')
        end = viewer.index("const savedPreferences=", start)
        helpers = viewer[start:end]
        js = """const assert=require('node:assert/strict');
""" + helpers + """
const input={version:1,lang:'ar',role:'qa',mapMode:'files',historyMode:'table',riskMode:'tests',guideMode:'signals',exportMode:'json',activeKinds:['import','fake','import'],filesPanelOpen:false,detailsPanelOpen:true,query:'private-query',selected:'private-file',secret:'private'};
const storage={getItem:key=>{assert.equal(key,PREF_KEY);return JSON.stringify(input)},setItem:(key,value)=>{assert.equal(key,PREF_KEY);global.saved=value}};
const read=safeReadPreferences(storage);
assert.deepEqual(JSON.parse(JSON.stringify(read)),{version:1,lang:'ar',role:'qa',mapMode:'files',historyMode:'table',riskMode:'tests',guideMode:'signals',exportMode:'json',activeKinds:['import'],filesPanelOpen:false,detailsPanelOpen:true});
const invalid=normalizePreferences({...input,historyMode:'query',riskMode:'custom',guideMode:'free text',exportMode:'https://example.test'});
for(const key of ['historyMode','riskMode','guideMode','exportMode','secret'])assert.equal(Object.hasOwn(invalid,key),false);
assert.equal(decodePreferences('{broken'),null);
assert.equal(decodePreferences(JSON.stringify({version:2,lang:'ar'})),null);
assert.equal(safeReadPreferences({getItem(){throw Error('denied')}}),null);
assert.equal(safeWritePreferences({setItem(){throw Error('quota')}},input),false);
assert.equal(safeWritePreferences(null,input),false);
assert.equal(safeWritePreferences(storage,input),true);
const written=JSON.parse(global.saved);
assert.deepEqual(Object.keys(written).sort(),['activeKinds','detailsPanelOpen','exportMode','filesPanelOpen','guideMode','historyMode','lang','mapMode','riskMode','role','version']);
assert.equal(JSON.stringify(written).includes('private-query'),false);
assert.equal(JSON.stringify(written).includes('private-file'),false);
assert.equal(JSON.stringify(written).includes('private'),false);
"""
        script = self.tmp / "viewer-preferences.js"
        script.write_text(js, "utf-8")
        run([NODE, str(script)])

    @unittest.skipUnless(NODE, "node required for embedded viewer behavior tests")
    def test_history_helpers_count_only_recorded_changes_and_risk_rows(self):
        viewer = (SKILL / "assets" / "atlas-viewer.html").read_text("utf-8")
        start = viewer.index("function scanTotals(")
        end = viewer.index("\nfunction displayTimestamp", start)
        helpers = viewer[start:end]
        js = "const assert=require('node:assert/strict');\n" + """
const files={'src/core.ts':{test:false},'src/unscored.ts':{test:false},'test/core.test.ts':{test:true}};
const risks={'src/core.ts':{score:7,impacted:2,tested:true},'test/core.test.ts':{score:0,tested:true}};
""" + helpers + """
const sessions=[{at:'2026-01-01T00:00:00Z',added:['src/new.ts'],modified:['src/core.ts'],deleted:['src/old.ts']}];
assert.deepEqual(scanTotals(sessions),{scans:1,added:1,modified:1,deleted:1});
assert.deepEqual(changeRows(sessions),[
  {at:'2026-01-01T00:00:00Z',action:'added',file:'src/new.ts'},
  {at:'2026-01-01T00:00:00Z',action:'modified',file:'src/core.ts'},
  {at:'2026-01-01T00:00:00Z',action:'deleted',file:'src/old.ts'}
]);
assert.deepEqual(riskSnapshotRows().map(([file])=>file),['src/core.ts']);
"""
        script = self.tmp / "viewer-history-risk.js"
        script.write_text(js, "utf-8")
        run([NODE, str(script)])

    @unittest.skipUnless(NODE, "node required for embedded viewer export tests")
    def test_export_context_is_bounded_and_briefs_are_bilingual(self):
        viewer = (SKILL / "assets" / "atlas-viewer.html").read_text("utf-8")
        start = viewer.index("function contextJson(")
        end = viewer.index("\nfunction tabExport()", start)
        helper = viewer[start:end]
        js = "const assert=require('node:assert/strict');\n" + """
const symbols=Array.from({length:105},(_,i)=>({name:`Symbol${i}`}));
const files={'src/core.ts':{lang:'ts',framework:'react',test:false,symbols}};
const fwd={'src/core.ts':[{to:'dep.ts',kind:'import'}]},rev={'src/core.ts':[{from:'consumer.ts',kind:'ref'}]};
const riskOf=()=>22,impact=()=>Array.from({length:105},(_,i)=>[`path/${i}.ts`,i+1]);
""" + helper + """
const data=contextJson('src/core.ts');
assert.equal(data.detected_symbol_total,105);
assert.equal(data.detected_symbols.length,100);
assert.equal(data.indirect_impact_total,105);
assert.equal(data.impact.length,100);
assert.deepEqual(data.truncated,{detected_symbols:5,indirect_impact:5});
"""
        script = self.tmp / "viewer-export.js"
        script.write_text(js, "utf-8")
        run([NODE, str(script)])
        for marker in (
            'briefLanguage:"Language"', 'briefLanguage:"اللغة"',
            'briefCaveat:"Static analysis is best-effort.',
            'briefCaveat:"التحليل الساكن استدلالي',
            't("briefShowing")', 't("testFilesReached")',
        ):
            self.assertIn(marker, viewer)

    @unittest.skipUnless(NODE, "node required for embedded viewer behavior tests")
    def test_search_and_relation_filters_change_the_visible_graph(self):
        viewer = (SKILL / "assets" / "atlas-viewer.html").read_text("utf-8")
        start = viewer.index("function graphModel(){")
        end = viewer.index("\nfunction positions", start)
        graph_model = viewer[start:end]
        harness = """const assert=require('node:assert/strict');
const files={'web/source.ts':{symbols:[]},'web/helper.ts':{symbols:[{name:'TargetSymbol'}]},'api/model.cs':{symbols:[{name:'NeedleSymbol'}]}};
const edges=[{from:'web/source.ts',to:'web/helper.ts',kind:'import'},{from:'web/source.ts',to:'api/model.cs',kind:'ref'},{from:'api/model.cs',to:'web/helper.ts',kind:'event'}];
const fwd=Object.create(null),rev=Object.create(null);for(const e of edges){(fwd[e.from]||=[]).push(e);(rev[e.to]||=[]).push(e)}
let activeKinds=new Set(['import','ref','event']),mapMode='files',query='',selected=null,selectedContext=null;
const activeEdges=()=>edges.filter(e=>activeKinds.has(e.kind));
const contexts=()=>{const out=Object.create(null);for(const f of Object.keys(files)){const c=contextOf(f);(out[c]||=[]).push(f)}return out};
function contextOf(f){const p=f.split('/');return p.length>1?p[0]:'(root)'}
function matchesFile(f){if(!query)return true;const q=query.toLowerCase(),n=files[f];return f.toLowerCase().includes(q)||(n&&(n.symbols||[]).some(x=>x.name.toLowerCase().includes(q)))}
const t=k=>k,run=(mode,q,kinds)=>{mapMode=mode;query=q;activeKinds=new Set(kinds);return graphModel()};
""" + graph_model + """
const filtered=run('files','',['import']);
assert.deepEqual(filtered.nodes.map(n=>n.id).sort(),['web/helper.ts','web/source.ts']);
assert.deepEqual(filtered.links.map(e=>e.kinds),[['import']]);
const symbolSearch=run('files','NeedleSymbol',['import','ref','event']);
assert.deepEqual(symbolSearch.nodes.map(n=>n.id),['api/model.cs']);
assert.equal(symbolSearch.links.length,0);
const contextSearch=run('contexts','NeedleSymbol',['import','ref','event']);
assert.deepEqual(contextSearch.nodes.map(n=>n.id),['api']);
assert.equal(contextSearch.links.length,0);
const noneSelected=run('files','',[]);
assert.ok(noneSelected.nodes.length>0);
assert.equal(noneSelected.links.length,0);
"""
        script = self.tmp / "viewer-graph.js"
        script.write_text(harness, "utf-8")
        run([NODE, str(script)])

    @unittest.skipUnless(NODE, "node required for embedded viewer behavior tests")
    def test_keyboard_shortcut_ignores_typing_and_accepts_slash_or_command_k(self):
        viewer = (SKILL / "assets" / "atlas-viewer.html").read_text("utf-8")
        start = viewer.index("function shouldFocusSearch(")
        end = viewer.index("\nconst savedPreferences", start)
        helper = viewer[start:end]
        js = "const assert=require('node:assert/strict');\n" + helper + """
const body={matches:()=>false,isContentEditable:false};
const input={matches:()=>true,isContentEditable:false};
assert.equal(shouldFocusSearch({key:'/',target:body}),true);
assert.equal(shouldFocusSearch({key:'/',target:input}),false);
assert.equal(shouldFocusSearch({key:'k',ctrlKey:true,target:input}),true);
assert.equal(shouldFocusSearch({key:'k',metaKey:true,target:body}),true);
assert.equal(shouldFocusSearch({key:'x',target:body}),false);
"""
        script = self.tmp / "viewer-keyboard.js"
        script.write_text(js, "utf-8")
        run([NODE, str(script)])


class PackagingAndActionTests(unittest.TestCase):
    def test_polyglot_example_is_self_contained_and_links_resolve(self):
        fixture = HERE / "fixtures" / "polyglot"
        example = HERE.parent / "examples" / "polyglot"
        for source in fixture.rglob("*"):
            if source.is_file():
                relative = source.relative_to(fixture)
                if "__pycache__" in relative.parts or relative.suffix == ".pyc":
                    continue
                self.assertEqual(source.read_bytes(), (example / relative).read_bytes(), str(relative))
        for name in ("CODE_ATLAS.md", "CODE_ATLAS.ar.md"):
            report = example / name
            for target in re.findall(r"\]\(([^)]+)\)", report.read_text("utf-8")):
                target = unquote(target.split()[0].strip("<>"))
                if target.startswith(("http:", "https:", "mailto:", "#")):
                    continue
                relative = target.split("#", 1)[0].split("?", 1)[0]
                if relative:
                    self.assertTrue((example / relative).exists(), f"{name}: {target}")

    def test_action_wires_boundary_input_to_strict_check(self):
        text = (HERE.parent / "action.yml").read_text("utf-8")
        self.assertIn("check_boundaries:", text)
        self.assertIn("CHECK_BOUNDARIES: ${{ inputs.check_boundaries }}", text)
        self.assertIn('if [[ "${CHECK_BOUNDARIES,,}" == "true" ]]', text)
        self.assertIn('CODE_ATLAS_IGNORE_CYCLES=1 python3 "$SKILL_DIR/scripts/atlas.py" check --root . --strict', text)

    @unittest.skipUnless(NPM and NODE, "npm and Node.js required")
    def test_npm_local_install_exposes_cli(self):
        package = HERE.parent
        prefix = Path(tempfile.mkdtemp())
        try:
            run([NPM, "install", "--prefix", str(prefix), "--no-audit", "--no-fund", "--ignore-scripts", str(package)])
            installed = prefix / "node_modules" / "code-atlas-repository"
            result = run([NODE, str(installed / "skills/code-atlas/scripts/atlas.mjs"), "--version"])
            self.assertEqual(result.stdout.strip(), "1.7.0")
            self.assertTrue((installed / "skills/code-atlas/scripts/mcp_stdio.mjs").is_file())
            self.assertTrue((installed / "skills/code-atlas/scripts/mcp_stdio.py").is_file())
            self.assertTrue((prefix / "node_modules/.bin/code-atlas").exists() or
                            (prefix / "node_modules/.bin/code-atlas.cmd").exists())
        finally:
            shutil.rmtree(prefix, ignore_errors=True)

    def test_version_metadata_is_synchronized(self):
        version = "1.7.0"
        self.assertIn(f'VERSION = "{version}"', (SKILL / "scripts/atlas.py").read_text("utf-8"))
        self.assertIn(f"const VERSION = '{version}'", (SKILL / "scripts/atlas.mjs").read_text("utf-8"))
        self.assertEqual(json.loads((HERE.parent / "package.json").read_text("utf-8"))["version"], version)
        self.assertEqual(json.loads((HERE.parent / ".claude-plugin/plugin.json").read_text("utf-8"))["version"], version)
        self.assertEqual(json.loads((HERE.parent / ".claude-plugin/marketplace.json").read_text("utf-8"))["plugins"][0]["version"], version)
        self.assertIn(f'version: "{version}"', (SKILL / "SKILL.md").read_text("utf-8"))
        self.assertIn(f"## [{version}]", (HERE.parent / "CHANGELOG.md").read_text("utf-8"))


@unittest.skipUnless(os.name == "nt", "Windows launchers run in Windows CI")
class WindowsLauncherTests(unittest.TestCase):
    def test_cmd_launcher(self):
        launcher = SKILL / "scripts" / "atlas.cmd"
        result = run([shutil.which("cmd") or "cmd.exe", "/c", "call", str(launcher), "--version"])
        self.assertEqual(result.stdout.strip(), "1.7.0")

    def test_cmd_falls_back_from_old_node(self):
        with tempfile.TemporaryDirectory() as temp:
            fake = Path(temp)
            (fake / "node.cmd").write_text("@echo off\r\necho 16\r\n", "utf-8")
            env = os.environ.copy()
            env["PATH"] = str(fake) + os.pathsep + env.get("PATH", "")
            result = run([shutil.which("cmd") or "cmd.exe", "/c", "call",
                          str(SKILL / "scripts" / "atlas.cmd"), "--version"], env=env)
            self.assertEqual(result.stdout.strip(), "1.7.0")

    def test_powershell_launcher(self):
        shell = shutil.which("pwsh") or shutil.which("powershell")
        if not shell:
            self.skipTest("PowerShell is unavailable")
        result = run([shell, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                      str(SKILL / "scripts" / "atlas.ps1"), "--version"])
        self.assertEqual(result.stdout.strip(), "1.7.0")

    def test_powershell_falls_back_from_old_node(self):
        shell = shutil.which("pwsh") or shutil.which("powershell")
        if not shell:
            self.skipTest("PowerShell is unavailable")
        with tempfile.TemporaryDirectory() as temp:
            fake = Path(temp)
            (fake / "node.cmd").write_text("@echo off\r\necho 16\r\n", "utf-8")
            env = os.environ.copy()
            env["PATH"] = str(fake) + os.pathsep + env.get("PATH", "")
            result = run([shell, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                          str(SKILL / "scripts" / "atlas.ps1"), "--version"], env=env)
            self.assertEqual(result.stdout.strip(), "1.7.0")

if __name__ == "__main__":
    unittest.main()
