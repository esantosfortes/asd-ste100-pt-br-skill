[English](README.md) | **Português (Brasil)**

# asd-ste100-pt-br-skill — Português Técnico Simplificado (pt-BR) para Agentes

[![CI](https://github.com/esantosfortes/asd-ste100-pt-br-skill/actions/workflows/ci.yml/badge.svg)](https://github.com/esantosfortes/asd-ste100-pt-br-skill/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/esantosfortes/asd-ste100-pt-br-skill)](https://github.com/esantosfortes/asd-ste100-pt-br-skill/releases/latest)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Skill de agente para Claude Code, Cursor, OpenAI/Codex e ferramentas compatíveis. Este skill reescreve textos densos, burocráticos ou ambíguos em **português brasileiro (pt-BR)** para frases curtas, ativas e com um único significado. O projeto adapta os princípios da norma [ASD-STE100 Simplified Technical English](https://www.asd-ste100.org/) para descrições de ferramentas, mensagens de erro, instruções entre agentes, prompts de sistema e documentação técnica.

> **Aviso importante:** a norma ASD-STE100 define **apenas inglês**. Não existe versão oficial da ASD em português. Todas as regras deste repositório são uma adaptação comunitária para o português brasileiro. O dicionário oficial de ~900 palavras da ASD não aparece neste projeto.

## Início rápido

```bash
npx skills add esantosfortes/asd-ste100-pt-br-skill
```

Depois, peça ao agente:

```text
Simplifique esta descrição de ferramenta em pt-BR
Reescreva esta mensagem de erro usando o preset Europarl (20/25)
Mostre antes e depois com as regras violadas
```

## Antes e depois

<!-- ste-lint: off -->

| Antes | Depois |
|---|---|
| "Esta ferramenta poderosa e robusta vai estar tentando realizar a sincronização do estado entre os diversos backends que foram configurados; caso um conflito seja detectado, ela pode resolvê-lo de forma fluida mediante a estratégia que foi definida, ou então o conflito será exibido para revisão manual." | "Esta ferramenta tenta sincronizar o estado entre os backends configurados. Se encontra um conflito, a ferramenta lê a estratégia definida. Se a estratégia permite resolução automática, a ferramenta pode resolver o conflito sem ação humana. Se a ferramenta não resolve o conflito, ela exibe o conflito para revisão manual." |
| "Possivelmente ocorreu um erro durante o processamento da sua solicitação devido a uma provável incompatibilidade no formato de dados esperado, a qual pode ter sido causada por uma versão desatualizada do cliente." | "Sua solicitação pode ter falhado. A causa provável é um formato de dados diferente do esperado pelo servidor. Uma versão antiga do cliente pode causar essa diferença. Verifique a versão do cliente." |

<!-- ste-lint: on -->

Na segunda linha, cada hedge (`pode ter falhado`, `provável`, `pode causar`) permanece intacto. O sistema não tem certeza da causa, então a reescrita mantém um hedge para cada afirmação incerta.

Veja mais exemplos em [`examples/antes-depois.md`](examples/antes-depois.md).

## O que muda no português brasileiro

Este skill não traduz regras do inglês ao pé da letra. Ele trata os problemas reais de clareza do português brasileiro:

<!-- ste-lint: off -->

| Regra em inglês (ASD-STE100) | Adaptação para pt-BR |
|---|---|
| ≤20 / ≤25 palavras por frase | **Preset padrão:** ≤22 / ≤27 palavras (folga para cadeias prepositivas). **Preset Europarl v7 (`--preset europarl`):** ≤20 / ≤25 palavras (corpus Europarl v7 pt–en: 49.147.826 palavras PT vs 49.216.896 EN → razão 0,999) |
| Voz ativa | Voz ativa, evitando também passiva sintética (`verifica-se`, `deve-se`) e sujeito indeterminado |
| Sem phrasal verbs (Regra 9.3) | Proibição de **gerundismo** (`vai estar verificando`) e de verbos em **"portuglês"** (`deployar`, `commitar`, `buildar`, `setar`), mantendo substantivos técnicos consagrados (`commit`, `deploy`, `branch`, `log`, `API`) |
| Noun clusters ≤3 palavras | Evitar cadeias com 4 ou mais preposições `de/do/da` seguidas |
| Verbo, não substantivo (Regra 3.7) | Eliminar nominalizações (`realizar a verificação`, `efetuar o envio`, `proceder à instalação`, `dar início`) |
| — | Eliminar burocratês (`no âmbito de`, `no que tange a`, `a fim de`, `mediante`, `outrossim`, `haja vista`) |
| — | No máximo um `que` relativo por frase |
| — | Desambiguar `deveria` (obrigação `deve`, recomendação ou expectativa incerta) |
| — | Permitir **imperativo (`você`)** ou **infinitivo impessoal**, mantendo uma única forma no mesmo documento |
| — | Um único tratamento (`você`, nunca misturar com `tu` ou `o senhor`) e consistência lexical pt-BR (`usuário` ≠ `utilizador`, `arquivo` ≠ `ficheiro`) |
| — | Evitar `o mesmo` como pronome, `onde` fora de lugar físico, `através de` para meio e abreviações (`etc.`, `ex.`, `e/ou`) |
| Preservar hedges | Lista dedicada de hedges em pt-BR (`pode`, `poderia`, `talvez`, `possivelmente`, `provavelmente`, `parece`, `tenta`) nunca sinalizados pelo linter |

<!-- ste-lint: on -->

Leia a derivação completa e todas as fontes (incluindo ISO 24495-1:2023, ISO/TS 24620-1:2015, Lei nº 15.263/2025 e Europarl v7) em [`references/regras-de-escrita.md`](references/regras-de-escrita.md).

## Modos, presets e opções no prompt

- **Modo `strict` (Rigoroso)**: procedimentos, mensagens de erro, descrições de ferramentas, prompts e instruções entre agentes. A rotação de sinônimos falha a verificação.
- **Modo `flavored` (Estilo STE)**: arquivos README, descrições de PR, changelogs e textos explicativos. A rotação de sinônimos vira apenas aviso (`advisory`).
- **Preset `default`**: até 22 palavras em instruções e até 27 palavras em descrições.
- **Preset `europarl`**: até 20 palavras em instruções e até 25 palavras em descrições.

Por padrão, o agente retorna **apenas o texto reescrito**, sem texto introdutório. Peça a tabela de regras quando quiser ver cada ajuste.

### Opções no prompt

Você escolhe opções em linguagem natural e combina várias no mesmo pedido:

| Opção | Valores | Como pedir |
|---|---|---|
| Modo | `strict` (padrão para instruções e erros) / `flavored` (prosa e README) | `modo rigoroso` / `modo estilo STE` |
| Preset de tamanho | `default` (22/27, padrão) / `europarl` (20/25) | `preset padrão (22/27)` / `preset Europarl (20/25)` |
| Forma verbal | Imperativo (`você`) / Infinitivo impessoal | `use imperativo (você)` / `use infinitivo impessoal` |
| Formato de saída | Apenas texto reescrito (padrão) / Tabela antes e depois | `mostre a tabela antes/depois` / `show the diff` |
| Validação no linter | Verificação opcional após a reescrita | `passe no linter depois` |

Exemplo combinando várias opções:

```text
/asd-ste100-pt-br modo rigoroso, preset Europarl (20/25), use infinitivo impessoal e mostre a tabela antes/depois:
<seu texto aqui>
```

> **Dica de velocidade:** ao usar modelos com raciocínio estendido, ajuste o esforço para **`low` ou `medium`**. Reescritas em linguagem controlada rodam em 1 turno (~5 a 15 segundos) em vez de gastar minutos em pensamento profundo.

## Linter determinístico

O script `scripts/ste-lint-pt-br.py` usa apenas a biblioteca padrão do Python (3.10+). Execute `--help` para listar todas as flags e `--list-rules` para ver os 19 IDs de regras.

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

### Flags da CLI

| Flag | Valores / padrão | Função |
|---|---|---|
| `--mode` | `strict` (padrão), `flavored` | Em `strict`, `synonym-rotation` falha. Em `flavored`, vira aviso (`advisory`). |
| `--preset` | `default` (padrão), `europarl` | `default`: 22/27 palavras. `europarl`: 20/25 palavras (razão Europarl v7 0,999). |
| `--kind` | `description` (padrão), `instruction` | Escolhe o limite de descrição ou de instrução do preset ativo. |
| `--max-words N` | inteiro ≥ 1 | Sobrescreve diretamente o limite máximo de palavras por frase. |
| `--baseline N` | inteiro ≥ 0 (padrão `0`) | Tolera até `N` violações obrigatórias (`hard`) antes de sair com código `1`. |
| `--disable r1,r2` | IDs separados por vírgula | Silencia regras específicas (consulte IDs em `--list-rules`). |
| `--compare A B` | dois arquivos | Compara original `A` com reescrita `B` quanto a números, códigos, URLs, citações, limites numéricos, inversão de direção (`no máximo` vs `pelo menos`), hedges, condições e negações. |
| `--check-additions` | flag (com `--compare`) | Sinaliza também novos números, códigos, URLs ou citações adicionados em `B`. |
| `--json` | flag | Emite JSON estruturado (`violations`, `hard_count`, `advisory_count`, `per_100_words`). |
| `--list-rules` | flag | Lista todas as 19 regras com nível (`hard`/`advisory`) e descrição. |
| `--selftest` | flag | Executa a suíte embutida de autotestes. |

| Nível | Regras |
|---|---|
| **Hard** (código de saída 1 acima de `--baseline`) | `semicolon`, `long-sentence`, `gerundismo`, `nominalization`, `officialese`, `marketing-adjective`, `portugles-slang`, `synonym-rotation` (advisory em `--mode flavored`), `mixed-address`, `dangling-conjunction` |
| **Advisory** (nunca falha a execução) | `passive-voice`, `deveria-modal`, `que-chain`, `de-chain`, `anaphoric-mesmo`, `compound-tense`, `abbreviation`, `imprecise-connective`, `mixed-instruction-form` |

O linter ignora cabeçalho YAML, blocos e trechos de código, URLs, citações entre «aspas angulares» e trechos entre `<!-- ste-lint: off -->` e `<!-- ste-lint: on -->`.

Execute a suíte completa de testes unitários e de regressão:

```bash
python3 -m unittest discover -s tests -v
```

## Instalação

### Claude Code

```bash
npx skills add esantosfortes/asd-ste100-pt-br-skill
```

Ou clone o repositório no diretório de skills:

```bash
git clone https://github.com/esantosfortes/asd-ste100-pt-br-skill "$HOME/.claude/skills/asd-ste100-pt-br"
```

### Cursor

```bash
npx skills add esantosfortes/asd-ste100-pt-br-skill -a cursor
```

Ou clone em `"$HOME/.cursor/skills/asd-ste100-pt-br"`. O repositório inclui `.claude-plugin/plugin.json` e `.cursor-plugin/plugin.json`.

### OpenAI / Codex e outras ferramentas

O repositório segue o padrão aberto [Agent Skills](https://agentskills.io) (`SKILL.md`) e traz `agents/openai.yaml`. Copie o diretório para `"$HOME/.agents/skills/asd-ste100-pt-br"` ou para `.agents/skills/` do seu projeto.

### Plugin Marketplace do Claude Code

```text
/plugin marketplace add esantosfortes/asd-ste100-pt-br-skill
/plugin install asd-ste100-pt-br@asd-ste100-pt-br
```

### Claude.ai e Claude Desktop (ZIP)

Baixe `asd-ste100-pt-br.zip` na [última release](https://github.com/esantosfortes/asd-ste100-pt-br-skill/releases/latest) e envie em **Settings → Capabilities → Skills**.

### Uso global em todas as sessões (opcional)

Para aplicar o núcleo do estilo automaticamente em qualquer projeto, copie o bloco pronto de [`INTEGRATION.md`](INTEGRATION.md) para seu `CLAUDE.md`, `AGENTS.md` ou `.github/copilot-instructions.md`.

## Outros skills de escrita em pt-BR (qual usar?)

| Skill | Quando usar |
|---|---|
| **asd-ste100-pt-br-skill** *(este repositório)* | Linguagem controlada rigorosa para agentes de IA, descrições de ferramentas, mensagens de erro e procedimentos |
| [ste80-humanizer-pt-br](https://github.com/esantosfortes/ste80-humanizer-pt-br) | Dois passos (des-IA e 80% STE) para blogs técnicos, documentação, runbooks e explicações |
| [avoid-ai-writing-pt-br](https://github.com/esantosfortes/avoid-ai-writing-pt-br) | Auditoria e reescrita multirregistro para LinkedIn BR, e-mails, WhatsApp, propostas comerciais e textos acadêmicos (ABNT/CNPq) |

## Créditos e licença

Licença MIT — veja [`LICENSE`](LICENSE).

Baseado nas ideias e práticas dos repositórios:

- [danyuchn/asd-ste100-skill](https://github.com/danyuchn/asd-ste100-skill) (skill original em inglês, MIT)
- [paulschell/asd-ste100-german-skill](https://github.com/paulschell/asd-ste100-german-skill) (adaptação alemã e derivação Europarl)
- [g4lb/asd-ste100-hebrew-skill](https://github.com/g4lb/asd-ste100-hebrew-skill) (adaptação hebraica, marcadores `ste-lint: off/on` e regra de um hedge por afirmação)
- [erwinete/asd-ste100-ru](https://github.com/erwinete/asd-ste100-ru) (adaptação russa, `--mode`, `INTEGRATION.md` e corpus de regressão)
- [anvyxhq/asd-ste100-multilingual](https://github.com/anvyxhq/asd-ste100-multilingual) (guia metodológico multilíngue)
