# Contributing

Contributions to improve the Brazilian Portuguese rules, examples, and linter are welcome.

## Guiding Principles

1. **Adapt to Brazilian Portuguese, do not translate English rules.** Every new rule should solve a real ambiguity in pt-BR technical writing.
2. **Never flag or remove hedges.** Words like `pode`, `poderia`, `talvez`, `possivelmente`, `provavelmente`, `parece`, and `tenta` express confidence and are content, not style.
3. **Hard rules must have near-zero false positives.** Put heuristic patterns (like passive voice or `deveria`) at `advisory` level, not `hard`.
4. **Keep the linter stdlib-only.** `scripts/ste-lint-pt-br.py` must run on Python 3.10+ with no third-party dependencies.
5. **Do not add ASD-STE100 copyrighted dictionary text.** The official ~900-word English dictionary cannot be redistributed.
6. **Keep all "Depois" examples lint-clean.** Wrap intentional bad "Antes" examples in `<!-- ste-lint: off -->` / `<!-- ste-lint: on -->`, never the rewritten "Depois" outputs.

## Before Opening a Pull Request

Run all checks locally:

```bash
python3 scripts/ste-lint-pt-br.py --selftest
python3 -m unittest discover -s tests -v
python3 scripts/ste-lint-pt-br.py --mode strict tests/test-02-clean.md
python3 scripts/ste-lint-pt-br.py --mode flavored \
  SKILL.md README.pt-BR.md INTEGRATION.md references/regras-de-escrita.md examples/antes-depois.md
```

When adding a new linter rule:
- Add both positive (must trigger) and negative (must not false-positive) cases in `selftest()` and `tests/test_linter.py`.
- Update `tests/test-01-dirty.md` and `SKILL.md` / `references/regras-de-escrita.md`.
