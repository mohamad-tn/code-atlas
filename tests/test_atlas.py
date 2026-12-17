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
    def test_check_passes_without_config(self):
        self.scan()
        out = run([*PY, "check", "--root", str(self.repo)])
        self.assertIn("nothing to check", out.stdout)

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
        self.assertIn("scripts/atlas.py\" check --root . --strict", text)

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
