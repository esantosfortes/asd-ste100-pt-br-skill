# Changelog

All notable changes to this project are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Fixed

- Resolved Snyk `E004` finding by removing instructions in `SKILL.md` that discouraged inspecting the bundled linter source code while preserving single-turn execution for standard rewrites.
- Resolved Snyk `W013` finding by removing `INTEGRATION.md` (which instructed modifying global `CLAUDE.md`/`AGENTS.md` files) and replacing `--clobber` in `.github/workflows/release.yml` with a non-destructive upload check.

### Added

- Added the live `skills.sh` install badge to `README.md` and `README.pt-BR.md`.

## [0.2.0] - 2027-01-01

### Added

- Added `--compare ORIGINAL REWRITE [--check-additions]` rewrite-fidelity check to `scripts/ste-lint-pt-br.py` (numbers, code spans/CLI flags, URLs, quotes, numeric bounds, threshold-direction flips, hedges, conditions, and negations).
- Added `.github/workflows/release.yml` (validates with `skills-ref` and attaches `asd-ste100-pt-br.zip` to GitHub Releases), `.claude-plugin/marketplace.json`, and `.github/ISSUE_TEMPLATE/false-positive.yml`.
- Added CI/Release/Python/MIT badges, reasoning-effort performance tip, Claude Desktop ZIP install steps, and cross-links across the three-repo `pt-BR` writing suite in `README.md` and `README.pt-BR.md`.

### Changed

- Hardened `.github/workflows/ci.yml` with explicit least-privilege `permissions` and `concurrency` cancellation.
- Upgraded `actions/checkout` and `actions/setup-python` to `@v7` (native Node.js 24) across CI and release workflows.

## [0.1.1] - 2026-12-30

### Added

- Documented natural-language prompt options (mode, sentence-length preset, instruction verb form, output format, and optional linter pass) with a combined `/asd-ste100-pt-br` example in `README.md`, `README.pt-BR.md`, and `SKILL.md`.
- Added the full `scripts/ste-lint-pt-br.py` CLI flags table and `--help` reference to `README.md` and `README.pt-BR.md`.

### Changed

- Optimized `SKILL.md` for faster single-turn rewrites by making it explicitly self-contained (skipping unnecessary reads of `references/`, `examples/`, and linter source code during standard rewrites).
- Scoped `scripts/ste-lint-pt-br.py` during agent rewrites to a single post-draft pass when explicitly requested or for long documents (> 500 words).

## [0.1.0] - 2026-12-30

### Added

- Initial Brazilian Portuguese ASD-STE100 adaptation (`SKILL.md`, `references/regras-de-escrita.md`, `examples/antes-depois.md`, `examples/linter-edge-cases.md`).
- Bilingual documentation (`README.md` in English and `README.pt-BR.md` in Brazilian Portuguese).
- Two configurable sentence-length presets: `default` (≤22 instructions / ≤27 descriptions) and `europarl` (≤20 instructions / ≤25 descriptions, backed by the Europarl v7 pt–en parallel corpus ratio 0.999).
- Support for consistent instruction verb forms: Imperativo (`você`) or Infinitivo impessoal per document, plus pragmatic Brazilian developer terminology rules (allowing established English tech nouns consistently while banning adapted "portuglês" slang verbs).
- Stdlib-only Python linter (`scripts/ste-lint-pt-br.py`) covering 19 pt-BR rules (10 hard, 9 advisory), `--mode strict|flavored`, `--preset default|europarl`, `--kind description|instruction`, `--max-words`, `--baseline`, `--disable`, `--json`, `--list-rules`, `--selftest`, and `<!-- ste-lint: off/on -->` markers.
- Multi-platform packaging: `.claude-plugin/plugin.json`, `.cursor-plugin/plugin.json`, `agents/openai.yaml`, `INTEGRATION.md`, and `.github/workflows/ci.yml`.
- Regression fixtures (`tests/test-01-dirty.md`, `tests/test-02-clean.md`) and Python `unittest` suite (`tests/test_linter.py`).

[0.2.0]: https://github.com/esantosfortes/asd-ste100-pt-br-skill/compare/v0.1.1...v0.2.0
[0.1.1]: https://github.com/esantosfortes/asd-ste100-pt-br-skill/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/esantosfortes/asd-ste100-pt-br-skill/releases/tag/v0.1.0
