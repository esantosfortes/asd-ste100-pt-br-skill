**English** | [Português (Brasil)](README.pt-BR.md)

# asd-ste100-pt-br-skill — Simplified Technical Portuguese (pt-BR) for Agent Output

[![CI](https://github.com/esantosfortes/asd-ste100-pt-br-skill/actions/workflows/ci.yml/badge.svg)](https://github.com/esantosfortes/asd-ste100-pt-br-skill/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/esantosfortes/asd-ste100-pt-br-skill)](https://github.com/esantosfortes/asd-ste100-pt-br-skill/releases/latest)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

An Agent Skill for Claude Code, Cursor, OpenAI/Codex, and compatible tools that rewrites dense, bureaucratic, or ambiguous **Brazilian Portuguese (pt-BR)** into short, active, single-meaning technical Portuguese. It adapts the principles of [ASD-STE100 Simplified Technical English](https://www.asd-ste100.org/) for AI agents, tool descriptions, error messages, inter-agent prompts, and technical documentation.

> **Disclaimer:** ASD-STE100 defines **English only**. No official Portuguese ASD-STE100 standard exists. Every Brazilian Portuguese rule in this repository is an unofficial adaptation of controlled-language principles, not an official ASD specification. This repository does **not** reproduce ASD's ~900-word English dictionary.

## Quick Start

```bash
npx skills add esantosfortes/asd-ste100-pt-br-skill
```

Then ask your agent in Portuguese or English:

```text
Simplifique esta descrição de ferramenta em pt-BR
Reescreva esta mensagem de erro usando o preset Europarl (20/25)
Mostre antes e depois com as regras violadas
```

## Before / After

| Before | After |
|---|---|
| "Esta ferramenta poderosa e robusta vai estar tentando realizar a sincronização do estado entre os diversos backends que foram configurados; caso um conflito seja detectado, ela pode resolvê-lo de forma fluida mediante a estratégia que foi definida, ou então o conflito será exibido para revisão manual." | "Esta ferramenta tenta sincronizar o estado entre os backends configurados. Se encontra um conflito, a ferramenta lê a estratégia definida. Se a estratégia permite resolução automática, a ferramenta pode resolver o conflito sem ação humana. Se a ferramenta não resolve o conflito, ela exibe o conflito para revisão manual." |
| "Possivelmente ocorreu um erro durante o processamento da sua solicitação devido a uma provável incompatibilidade no formato de dados esperado, a qual pode ter sido causada por uma versão desatualizada do cliente." | "Sua solicitação pode ter falhado. A causa provável é um formato de dados diferente do esperado pelo servidor. Uma versão antiga do cliente pode causar essa diferença. Verifique a versão do cliente." |

Notice the second row: every hedge (`pode ter falhado`, `provável`, `pode causar`) stays a hedge, with **one hedge per uncertain claim** after splitting sentences.

More worked examples: [`examples/antes-depois.md`](examples/antes-depois.md).

## What Is Different in Brazilian Portuguese

This skill does not translate English rules word for word. It replaces English-only pitfalls with the actual ambiguity sources of Brazilian Portuguese:

| English ASD-STE100 rule | Brazilian Portuguese adaptation |
|---|---|
| ≤20 / ≤25 words per sentence | **Default preset:** ≤22 / ≤27 words (extra room for pt-BR prepositional chains). **Europarl v7 preset (`--preset europarl`):** ≤20 / ≤25 words (from the Europarl v7 pt–en parallel corpus: 49,147,826 PT vs 49,216,896 EN words → ratio 0.999) |
| Active voice | Active voice — also catches synthetic passive (`verifica-se`, `deve-se`) and indeterminate 3rd-person plural |
| No phrasal verbs (Rule 9.3) | Replaced by banning **gerundismo** (`vai estar verificando`, `estará enviando`) and **"portuglês" slang verbs** (`deployar`, `commitar`, `buildar`, `mergear`, `startar`, `setar`) while keeping established English technical nouns (`commit`, `deploy`, `branch`, `log`, `API`) consistently |
| Noun clusters ≤3 words | Avoid 4+ chained `de/do/da` prepositional phrases |
| Verb, not noun (Rule 3.7) | Ban Brazilian support-verb nominalizations (`realizar a verificação`, `efetuar o envio`, `proceder à instalação`, `dar início`) |
| — | Ban Brazilian *burocratês / juridiquês* (`no âmbito de`, `no que tange a`, `a fim de`, `mediante`, `outrossim`, `haja vista`, `consoante`) |
| — | At most one relative `que` clause per sentence |
| — | Disambiguate `deveria` (obligation `deve` vs recommendation vs expectation hedge) |
| — | Allow **Imperativo (`você`)** OR **Infinitivo impessoal** for instructions, enforcing strict consistency per document |
| — | One form of address per document (never mix `você`, `tu`, `o senhor`) and pt-BR lexical consistency (never mix `usuário`/`utilizador`, `arquivo`/`ficheiro`) |
| — | Flag `o mesmo` used as a pronoun, `onde` for non-places, `através de` for means, and prose abbreviations (`etc.`, `ex.`, `e/ou`) |
| Keep hedges | Preserved with a pt-BR hedge list (`pode`, `poderia`, `talvez`, `possivelmente`, `provavelmente`, `parece`, `tenta`) — never stripped or flagged |

Full rule derivation and references (including ISO 24495-1:2023, ISO/TS 24620-1:2015, Brazil's Lei nº 15.263/2025 *Política Nacional de Linguagem Simples*, and Europarl v7): [`references/regras-de-escrita.md`](references/regras-de-escrita.md).

## Modes, Presets, and Prompt Options

- **`strict` mode** (procedures, error messages, tool descriptions, inter-agent instructions, system prompts): all rules enforced; `synonym-rotation` is a hard error.
- **`flavored` mode** (READMEs, PR descriptions, changelogs, explanatory prose): structural rules enforced; `synonym-rotation` is advisory.
- **`default` preset**: ≤22 words (instructions) / ≤27 words (descriptions).
- **`europarl` preset**: ≤20 words (instructions) / ≤25 words (descriptions).

Default agent output is **the rewritten Brazilian Portuguese text alone** (plus an optional single `Mantido como está:` line if a longer phrasing had to stay to preserve precision). Ask for a diff or rule table to see every rule applied.

### Prompt options in chat

Agent Skills accept options in natural language. Combine any of these in a single request:

| Option | Values | Example phrasing |
|---|---|---|
| Mode | `strict` (default for procedures/errors) / `flavored` (prose/README) | `modo rigoroso` / `modo estilo STE` |
| Sentence-length preset | `default` (22/27, default) / `europarl` (20/25) | `preset padrão (22/27)` / `preset Europarl (20/25)` |
| Instruction verb form | Imperativo (`você`) / Infinitivo impessoal | `use imperativo (você)` / `use infinitivo impessoal` |
| Output format | Rewritten text only (default) / Before-and-after rule table | `mostre a tabela antes/depois` / `show the diff` |
| Linter check | Optional post-rewrite verification | `passe no linter depois` / `run the linter on the result` |

Example combining multiple options:

```text
/asd-ste100-pt-br modo rigoroso, preset Europarl (20/25), use infinitivo impessoal e mostre a tabela antes/depois:
<seu texto aqui>
```

> **Performance tip:** When using reasoning/thinking models, set reasoning effort to **`low` or `medium`**. Controlled-language rewrites run in a single turn (~5–15s) instead of spending minutes in deep thinking.

## The Linter

`scripts/ste-lint-pt-br.py` uses only the Python standard library (Python 3.10+). Run `--help` for CLI flags and `--list-rules` for all 19 rule IDs.

```bash
python3 scripts/ste-lint-pt-br.py --help
python3 scripts/ste-lint-pt-br.py --selftest
python3 scripts/ste-lint-pt-br.py --list-rules
python3 scripts/ste-lint-pt-br.py arquivo.md
python3 scripts/ste-lint-pt-br.py --preset europarl --kind instruction manual.md
python3 scripts/ste-lint-pt-br.py --mode flavored README.pt-BR.md
python3 scripts/ste-lint-pt-br.py --compare original.md reescrita.md --check-additions
printf '%s\n' 'Realize a verificação; o robô vai estar enviando o log.' | python3 scripts/ste-lint-pt-br.py --json
```

### CLI flags

| Flag | Values / default | Description |
|---|---|---|
| `--mode` | `strict` (default), `flavored` | `strict`: `synonym-rotation` is hard. `flavored`: `synonym-rotation` is advisory. |
| `--preset` | `default` (default), `europarl` | `default`: 22/27 words. `europarl`: 20/25 words (Europarl v7 pt–en ratio 0.999). |
| `--kind` | `description` (default), `instruction` | Selects the description or instruction word cap from the active preset. |
| `--max-words N` | integer ≥ 1 | Overrides the sentence word limit directly. |
| `--baseline N` | integer ≥ 0 (default `0`) | Tolerates up to `N` hard violations before exiting with code `1`. |
| `--disable r1,r2` | comma-separated rule IDs | Silences named rules (list IDs with `--list-rules`). |
| `--compare A B` | two file paths | Compares original `A` vs. rewrite `B` for dropped numbers, code, URLs, quotes, numeric bounds, threshold-direction flips (`no máximo` ↔ `pelo menos`, `<` ↔ `>`), hedges, conditions, and negations. |
| `--check-additions` | flag (with `--compare`) | Also flags new numbers, code spans, URLs, or quotes introduced in `B`. |
| `--json` | flag | Prints structured JSON (`violations`, `hard_count`, `advisory_count`, `per_100_words`). |
| `--list-rules` | flag | Prints all 19 rules with `[hard]` / `[advisory]` tags and descriptions. |
| `--selftest` | flag | Runs the built-in self-test suite. |

| Level | Rules |
|---|---|
| **Hard** (exit 1 when > `--baseline`) | `semicolon`, `long-sentence`, `gerundismo`, `nominalization`, `officialese`, `marketing-adjective`, `portugles-slang`, `synonym-rotation` (advisory in `--mode flavored`), `mixed-address`, `dangling-conjunction` |
| **Advisory** (never fails exit code) | `passive-voice`, `deveria-modal`, `que-chain`, `de-chain`, `anaphoric-mesmo`, `compound-tense`, `abbreviation`, `imprecise-connective`, `mixed-instruction-form` |

- Exit codes: `0` pass, `1` hard violations exceed `--baseline`, `2` usage or file error.
- Skips YAML front matter, fenced/inline code, URLs, guillemet quotes (`«…»`), and blocks between `<!-- ste-lint: off -->` and `<!-- ste-lint: on -->`.
- Never flags hedges.
- Run the full unit and regression test suite:

```bash
python3 -m unittest discover -s tests -v
```

## Installation

### Claude Code

```bash
npx skills add esantosfortes/asd-ste100-pt-br-skill
```

Or clone directly into your skills directory:

```bash
git clone https://github.com/esantosfortes/asd-ste100-pt-br-skill "$HOME/.claude/skills/asd-ste100-pt-br"
```

### Cursor

```bash
npx skills add esantosfortes/asd-ste100-pt-br-skill -a cursor
```

Or clone into `"$HOME/.cursor/skills/asd-ste100-pt-br"`. The repository includes both `.claude-plugin/plugin.json` and `.cursor-plugin/plugin.json`.

### OpenAI / Codex and Other Agent Skills Tools

The repository follows the open [Agent Skills](https://agentskills.io) format (`SKILL.md`) and includes `agents/openai.yaml`. Copy the folder into `"$HOME/.agents/skills/asd-ste100-pt-br"` (or your project's `.agents/skills/`).

### Claude Code Plugin Marketplace

```text
/plugin marketplace add esantosfortes/asd-ste100-pt-br-skill
/plugin install asd-ste100-pt-br@asd-ste100-pt-br
```

### Claude.ai & Claude Desktop (ZIP)

Download `asd-ste100-pt-br.zip` from the [latest release](https://github.com/esantosfortes/asd-ste100-pt-br-skill/releases/latest) and upload it under **Settings → Capabilities → Skills**.

### Optional Global Style Block

To apply the core pt-BR simplified style by default across all sessions, see [`INTEGRATION.md`](INTEGRATION.md) for a copy-paste snippet for `CLAUDE.md`, `AGENTS.md`, or `.github/copilot-instructions.md`.

## Related pt-BR Writing Skills

| Skill | Best for |
|---|---|
| **asd-ste100-pt-br-skill** *(this repo)* | Strict controlled-language rewrites for AI agents, tool descriptions, error messages, and operational procedures |
| [ste80-humanizer-pt-br](https://github.com/esantosfortes/ste80-humanizer-pt-br) | Two-pass de-AI + 80% STE for technical blogs, docs, runbooks, and explanations |
| [avoid-ai-writing-pt-br](https://github.com/esantosfortes/avoid-ai-writing-pt-br) | Multi-register prose auditing & rewriting for LinkedIn BR, emails, WhatsApp, commercial proposals, and ABNT/CNPq academic writing |

## Attribution and License

MIT License — see [`LICENSE`](LICENSE).

Built on ideas and patterns from:
- [danyuchn/asd-ste100-skill](https://github.com/danyuchn/asd-ste100-skill) (original English skill, MIT)
- [paulschell/asd-ste100-german-skill](https://github.com/paulschell/asd-ste100-german-skill) (German adaptation & Europarl derivation)
- [g4lb/asd-ste100-hebrew-skill](https://github.com/g4lb/asd-ste100-hebrew-skill) (Hebrew adaptation, `ste-lint: off/on`, one-hedge-per-claim rule)
- [erwinete/asd-ste100-ru](https://github.com/erwinete/asd-ste100-ru) (Russian adaptation, `--mode`, `INTEGRATION.md`, regression tests)
- [anvyxhq/asd-ste100-multilingual](https://github.com/anvyxhq/asd-ste100-multilingual) (multilingual corpus-driven design guide)
