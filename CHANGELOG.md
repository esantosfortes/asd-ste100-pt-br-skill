# Changelog

All notable changes to this project are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-12-30

### Added

- Initial Brazilian Portuguese ASD-STE100 adaptation (`SKILL.md`, `references/regras-de-escrita.md`, `examples/antes-depois.md`, `examples/linter-edge-cases.md`).
- Bilingual documentation (`README.md` in English and `README.pt-BR.md` in Brazilian Portuguese).
- Two configurable sentence-length presets: `default` (≤22 instructions / ≤27 descriptions) and `europarl` (≤20 instructions / ≤25 descriptions, backed by the Europarl v7 pt–en parallel corpus ratio 0.999).
- Support for consistent instruction verb forms: Imperativo (`você`) or Infinitivo impessoal per document, plus pragmatic Brazilian developer terminology rules (allowing established English tech nouns consistently while banning adapted "portuglês" slang verbs).
- Stdlib-only Python linter (`scripts/ste-lint-pt-br.py`) covering 19 pt-BR rules (10 hard, 9 advisory), `--mode strict|flavored`, `--preset default|europarl`, `--kind description|instruction`, `--max-words`, `--baseline`, `--disable`, `--json`, `--list-rules`, `--selftest`, and `<!-- ste-lint: off/on -->` markers.
- Multi-platform packaging: `.claude-plugin/plugin.json`, `.cursor-plugin/plugin.json`, `agents/openai.yaml`, `INTEGRATION.md`, and `.github/workflows/ci.yml`.
- Regression fixtures (`tests/test-01-dirty.md`, `tests/test-02-clean.md`) and Python `unittest` suite (`tests/test_linter.py`).
