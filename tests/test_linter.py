"""Suíte de testes unitários e de regressão para scripts/ste-lint-pt-br.py."""

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
LINTER_PATH = REPO_ROOT / "scripts" / "ste-lint-pt-br.py"

SPEC = importlib.util.spec_from_file_location("ste_lint_pt_br", LINTER_PATH)
ste_lint = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ste_lint)


def run_cli(*args, stdin_text=None):
    return subprocess.run(
        [sys.executable, str(LINTER_PATH), *args],
        input=stdin_text,
        text=True,
        capture_output=True,
        check=False,
    )


class TestRegressionFixtures(unittest.TestCase):
    def test_dirty_fixture_triggers_all_rules(self):
        dirty_path = REPO_ROOT / "tests" / "test-01-dirty.md"
        text = dirty_path.read_text(encoding="utf-8")
        findings, words = ste_lint.lint(text, filename=str(dirty_path), mode="strict")
        hit_rules = {f["rule"] for f in findings}
        self.assertGreater(words, 50)
        self.assertEqual(
            hit_rules,
            ste_lint.ALL_RULE_IDS,
            f"Regras ausentes no fixture sujo: {sorted(ste_lint.ALL_RULE_IDS - hit_rules)}",
        )

    def test_clean_fixture_has_zero_findings_default_and_europarl(self):
        clean_path = REPO_ROOT / "tests" / "test-02-clean.md"
        text = clean_path.read_text(encoding="utf-8")
        for preset in ("default", "europarl"):
            for kind in ("description", "instruction"):
                findings, _ = ste_lint.lint(
                    text,
                    filename=str(clean_path),
                    preset=preset,
                    kind=kind,
                    mode="strict",
                )
                self.assertEqual(
                    findings,
                    [],
                    f"Fixture limpo disparou achados com preset={preset}, kind={kind}: {findings}",
                )

    def test_edge_cases_fixture_detects_two_dangling_conjunctions(self):
        edge_path = REPO_ROOT / "examples" / "linter-edge-cases.md"
        text = edge_path.read_text(encoding="utf-8")
        findings, _ = ste_lint.lint(text, filename=str(edge_path), mode="strict")
        dangling = [f for f in findings if f["rule"] == "dangling-conjunction"]
        self.assertEqual(len(dangling), 2, f"Esperado 2 conjunções pendentes, obtido: {findings}")


class TestPresetsModesAndCLI(unittest.TestCase):
    def test_selftest_exits_zero(self):
        res = run_cli("--selftest")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("OK", res.stdout)

    def test_list_rules_shows_all_rules(self):
        res = run_cli("--list-rules")
        self.assertEqual(res.returncode, 0, res.stderr)
        for rule_id in ste_lint.ALL_RULE_IDS:
            self.assertIn(rule_id, res.stdout)

    def test_preset_default_vs_europarl_via_cli(self):
        sent_26 = " ".join(["termo"] * 26) + ".\n"
        res_default = run_cli("--preset", "default", "--kind", "description", stdin_text=sent_26)
        res_europarl = run_cli("--preset", "europarl", "--kind", "description", stdin_text=sent_26)
        self.assertEqual(res_default.returncode, 0, res_default.stdout)
        self.assertEqual(res_europarl.returncode, 1, res_europarl.stdout)
        self.assertIn("long-sentence", res_europarl.stdout)

    def test_mode_strict_vs_flavored_for_synonym_rotation(self):
        text = "Verifique o arquivo. Depois cheque o resultado.\n"
        res_strict = run_cli("--mode", "strict", stdin_text=text)
        res_flavored = run_cli("--mode", "flavored", stdin_text=text)
        self.assertEqual(res_strict.returncode, 1)
        self.assertEqual(res_flavored.returncode, 0)
        self.assertIn("[ADVISORY] synonym-rotation", res_flavored.stdout)

    def test_json_output_structure(self):
        text = "Realize a verificação; o robô vai estar enviando o log.\n"
        res = run_cli("--json", stdin_text=text)
        self.assertEqual(res.returncode, 1)
        data = json.loads(res.stdout)
        for key in (
            "mode",
            "preset",
            "kind",
            "max_words",
            "words",
            "count",
            "hard_count",
            "advisory_count",
            "baseline",
            "per_100_words",
            "violations",
        ):
            self.assertIn(key, data)
        self.assertEqual(data["preset"], "default")
        self.assertEqual(data["max_words"], 27)
        self.assertGreaterEqual(data["hard_count"], 3)

    def test_baseline_and_disable(self):
        text = "Abra o arquivo; leia a linha 3.\n"
        res_base = run_cli("--baseline", "1", stdin_text=text)
        res_dis = run_cli("--disable", "semicolon", stdin_text=text)
        self.assertEqual(res_base.returncode, 0)
        self.assertEqual(res_dis.returncode, 0)

    def test_invalid_inputs_return_exit_code_2(self):
        self.assertEqual(run_cli("--disable", "regra-inexistente", stdin_text="Oi.").returncode, 2)
        self.assertEqual(run_cli("--baseline", "-1", stdin_text="Oi.").returncode, 2)
        self.assertEqual(run_cli("--max-words", "0", stdin_text="Oi.").returncode, 2)
        self.assertEqual(run_cli("arquivo-que-nao-existe.md").returncode, 2)

    def test_pt_br_vs_pt_pt_synonym_rotation(self):
        text = "O usuário abre o arquivo. O utilizador salva o ficheiro.\n"
        findings, _ = ste_lint.lint(text, mode="strict")
        syn = [f for f in findings if f["rule"] == "synonym-rotation"]
        self.assertEqual(len(syn), 2)

    def test_portugles_allows_english_nouns_bans_slang_verbs(self):
        clean = "Faça o deploy da branch após revisar o commit no log.\n"
        dirty = "Precisa deployar a branch depois de commitar e setar a porta.\n"
        self.assertEqual(ste_lint.lint(clean)[0], [])
        dirty_rules = [f["rule"] for f in ste_lint.lint(dirty)[0] if f["rule"] == "portugles-slang"]
        self.assertEqual(len(dirty_rules), 3)

    def test_compare_cli_detects_losses_direction_flip_and_additions(self):
        with tempfile.TemporaryDirectory() as tmp:
            a = Path(tmp) / "orig.md"
            b = Path(tmp) / "bad.md"
            c = Path(tmp) / "good.md"
            a.write_text(
                "Tente no máximo 3 vezes com `--strict` se a API falhar (p < 0.05). Talvez o cache expire.\n",
                encoding="utf-8",
            )
            b.write_text(
                "Tente pelo menos 3 vezes em 40 ms (p > 0.05). O cache expirou.\n",
                encoding="utf-8",
            )
            c.write_text(
                "Se a API falhar (p < 0.05), tente no máximo 3 vezes com `--strict`. Talvez o cache expire.\n",
                encoding="utf-8",
            )
            res_bad = run_cli("--compare", str(a), str(b), "--check-additions", "--json")
            self.assertEqual(res_bad.returncode, 1)
            rules = {v["rule"] for v in json.loads(res_bad.stdout)["violations"]}
            self.assertTrue(
                {"fidelity-direction", "fidelity-code", "fidelity-condition", "fidelity-certainty", "fidelity-number"}
                <= rules,
                rules,
            )
            res_good = run_cli("--compare", str(a), str(c), "--check-additions")
            self.assertEqual(res_good.returncode, 0, res_good.stdout)

    def test_self_lint_portuguese_docs_pass_in_flavored_mode(self):
        docs = [
            "SKILL.md",
            "README.pt-BR.md",
            "INTEGRATION.md",
            "references/regras-de-escrita.md",
            "examples/antes-depois.md",
        ]
        res = run_cli("--mode", "flavored", *[str(REPO_ROOT / d) for d in docs])
        self.assertEqual(
            res.returncode,
            0,
            f"Documentação pt-BR falhou no auto-lint:\n{res.stdout}\n{res.stderr}",
        )


if __name__ == "__main__":
    unittest.main()
