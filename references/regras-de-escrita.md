# Regras de Escrita em Português Técnico Simplificado (pt-BR)

Este documento explica como as regras brasileiras deste skill derivam dos princípios da norma ASD-STE100. A ASD-STE100 define apenas inglês. Cada regra específica de português abaixo é uma adaptação deste projeto, não uma norma oficial da ASD.

## O que é a ASD-STE100

A ASD-STE100 (Simplified Technical English) é uma linguagem natural controlada criada em 1986 (AECMA PSC-85-16598). A associação hoje chamada ASD (AeroSpace and Defense Industries Association of Europe) mantém a norma. O objetivo original era impedir erros de leitura em manuais de manutenção de aeronaves. Muitos técnicos não eram nativos em inglês e não podiam consultar o autor.

A edição atual é a **Issue 9 (janeiro de 2025)**. Ela reúne **53 regras de escrita em 9 seções** e cerca de **900 palavras aprovadas** (um sentido e uma classe gramatical por palavra). A norma lista ainda cerca de 1.200 palavras a evitar e permite um glossário técnico por organização. O documento oficial é gratuito sob solicitação no site da ASD, mas **não pode ser redistribuído** sem autorização escrita da ASD. Por isso, o dicionário oficial não aparece neste repositório.

## Mapeamento: ASD-STE100 (Inglês) → Português Brasileiro (pt-BR)

<!-- ste-lint: off -->

| Regra na ASD-STE100 (Inglês) | Regra neste skill (pt-BR) | Tipo |
|---|---|---|
| ≤20 palavras (instrução) / ≤25 (descrição) | Padrão pt-BR: ≤22 / ≤27. Preset Europarl v7: ≤20 / ≤25 | adaptada |
| Voz ativa; passiva só se ator desconhecido | Voz ativa; evitar passiva analítica, passiva sintética (`-se`) e sujeito indeterminado | adaptada |
| Sem Present Perfect; apenas tempos simples | Permitir presente, pretérito perfeito simples, futuro simples, infinitivo e imperativo; evitar mais-que-perfeito e locuções empilhadas | adaptada |
| Verbo no lugar de substantivo (Regra 3.7) | Eliminar nominalizações com verbos-suporte (`realizar`, `efetuar`, `proceder à`, `fazer a`, `dar início`) | adaptada |
| Sem phrasal verbs (Regra 9.3) | Não se aplica ao português; substituída por proibição de **gerundismo** e de verbos de gíria em **"portuglês"** (`deployar`, `commitar`, `setar`) | substituída |
| Noun clusters ≤3 palavras | Evitar cadeias com 4 ou mais preposições `de/do/da` seguidas | adaptada |
| Sem ponto e vírgula (Regra 8.1) | Igual: nenhum `;` fora de código | mantida |
| Uma instrução por frase | Igual | mantida |
| Sem elipse (não omitir palavras essenciais) | Igual: manter sujeito, verbo e artigo explícitos | mantida |
| Um termo, um significado | Igual (verificado por consistência interna e contra mistura pt-BR / pt-PT) | mantida |
| Preservar hedges (extensão do skill original) | Igual, com lista pt-BR e regra de um hedge por afirmação incerta | mantida |
| — | Sem burocratês / juridiquês (`no âmbito de`, `a fim de`, `mediante`, `outrossim`) | nova |
| — | No máximo um `que` relativo por frase (evitar queísmo) | nova |
| — | Desambiguar `deveria` (obrigação vs recomendação vs expectativa/hedge) | nova |
| — | Consistência da forma de instrução: só imperativo (`você`) **ou** só infinitivo no mesmo texto | nova |
| — | Um único tratamento por documento (sem misturar `você`, `tu` e `o senhor`) | nova |
| — | Proibir `o mesmo` como pronome, `onde` para não-lugares, `através de` para meio e abreviações (`etc.`, `ex.`, `e/ou`) | nova |
| — | Política pragmática de termos técnicos em inglês (`commit`, `deploy`, `branch`, `log`) com consistência | nova |

<!-- ste-lint: on -->

## Derivação dos limites de tamanho de frase

O guia multilíngue de [anvyxhq/asd-ste100-multilingual](https://github.com/anvyxhq/asd-ste100-multilingual) recomenda derivar limites de palavras a partir de um corpus paralelo bilíngue em vez de adivinhar. No corpus paralelo **Europarl v7 (Português–Inglês)**, após alinhamento de frases e remoção de XML:

- Frases alinhadas: **1.960.407**
- Palavras em português: **49.147.826**
- Palavras em inglês: **49.216.896**
- Razão PT / EN: **0,9986** (praticamente 1,00)

Multiplicando os limites da ASD-STE100 pela razão do Europarl v7:

- Instruções: `20 × 0,9986 = 19,97` → **20 palavras**
- Descrições: `25 × 0,9986 = 24,96` → **25 palavras**

**Por que existem dois presets neste repositório?**

O português compensa artigos e preposições extras com contrações (`do`, `da`, `no`, `na`, `pelo`), pronomes ocultos na conjugação e menos verbos auxiliares. Por isso a razão global no Europarl v7 fica em 0,999. Contudo, o Europarl reflete discursos parlamentares em português europeu. Na escrita técnica brasileira, nomes compostos exigem preposições explícitas onde o inglês empilha substantivos. Por exemplo: `high pressure fuel pump inlet valve` tem 6 palavras em inglês, mas `válvula de entrada da bomba de combustível de alta pressão` tem 10 palavras em pt-BR.

Para equilibrar concisão e naturalidade técnica em pt-BR:

1. **Preset padrão (`default`) — 22 / 27 palavras**: oferece margem de duas palavras para expressões técnicas prepositivas brasileiras sem permitir períodos arrastados.
2. **Preset Europarl (`europarl`) — 20 / 25 palavras**: disponível via `--preset europarl` no linter e por pedido explícito ao agente para quem deseja paridade estrita com o Europarl v7 e a ASD-STE100.

No linter, um "token de palavra" é qualquer sequência separada por espaço que contenha pelo menos uma letra ou dígito. Código inline entre crases não entra na contagem, pontuação isolada não conta e cada URL conta como uma palavra.

## Por que o português brasileiro precisa de regras próprias

**Voz passiva sintética (`-se`) e sujeito indeterminado.** Além da passiva analítica (`O arquivo foi removido`), o português oculta o agente com `-se` (`Remove-se o arquivo`, `Deve-se testar`). O idioma também omite o sujeito na 3ª pessoa do plural (`Apagam os logs`). Em mensagens entre agentes de IA, esconder quem age gera ambiguidade operacional. O agente chamador não sabe se ele executa o passo ou se o serviço chamado já o executou.

**Nominalização com verbos-suporte.** A redação técnica corporativa brasileira troca verbos fortes por substantivos terminados em `-ção`, `-são` e `-mento` apoiados em verbos vazios (`realizar`, `efetuar`, `proceder à`, `fazer a`, `dar início`). Substituir `realize a verificação do arquivo` por `verifique o arquivo` encurta a frase e deixa a ação evidente.

**Gerundismo.** Construções como `vai estar verificando` e `estará enviando` alongam o verbo sem acrescentar sentido. O futuro simples (`verificará`) ou o presente (`verifica`) comunica o mesmo fato com menos ruído. O linter distingue gerundismo de estados progressivos legítimos com hedge (`o servidor pode estar processando a fila agora` não gera alerta).

**Burocratês e juridiquês.** Expressões como `no âmbito de`, `no que tange a`, `a fim de`, `com o intuito de`, `mediante`, `outrossim`, `haja vista` e `consoante` inflam o texto e prejudicam tradução automática e leitura por modelos. A **Lei nº 15.263/2025** (Política Nacional de Linguagem Simples) também orienta a administração pública brasileira a preferir voz ativa, ordem direta e palavras comuns.

**Cadeias de `que` e cadeias de `de/do/da`.** O português usa `que` como conjunção integrante e pronome relativo. Empilhar vários `que` na mesma frase cria ambiguidade de antecedente. Da mesma forma, encadear quatro ou mais preposições `de/do/da` reproduz o problema dos *noun clusters* longos do inglês.

**O modal `deveria`.** Assim como `sollte` no alemão, `deveria` mistura obrigação, recomendação e expectativa incerta. Reescreva como `deve` (obrigação), `recomendamos` (recomendação) ou torne explícita a incerteza sem transformá-la em fato.

**Forma das instruções e tratamento.** No Brasil, documentação de software usa sobretudo imperativo na 3ª pessoa (`você`: *"Abra o arquivo"*), enquanto manuais industriais e checklists preferem infinitivo impessoal (*"Abrir o arquivo"*). Ambas as formas são claras — o problema é misturá-las no mesmo texto, ou alternar `você`, `tu` e `o senhor`.

**Política pragmática de termos técnicos vs "portuglês".** Desenvolvedores brasileiros usam naturalmente substantivos técnicos em inglês (`commit`, `deploy`, `branch`, `pull request`, `log`, `cache`, `endpoint`, `prompt`, `token`, `API`). Traduzir tudo à força (`ramificação`, `registro de eventos`) frequentemente soa artificial e afasta o leitor do termo usado na ferramenta. A regra aqui mantém esses substantivos consagrados — exigindo consistência — e veta verbos de gíria adaptados (`deployar`, `commitar`, `buildar`, `mergear`, `startar`, `setar`, `skipar`, `debugar`).

**Números, datas e ortografia (CLDR pt-BR e Acordo Ortográfico de 1990).** Siga o Acordo Ortográfico vigente no Brasil (Decreto nº 6.583/2008). Em prosa brasileira, use vírgula decimal (`3,14`) e relógio de 24 horas (`14h30` ou `14:30`). Em contextos técnicos ou interoperáveis entre agentes, prefira datas ISO (`2026-12-30`) ou o padrão brasileiro explícito (`30/12/2026`) com consistência no documento.

## Lista de hedges protegidos em pt-BR

Estas palavras expressam o grau de certeza do autor. O skill **nunca** remove nem fortalece essas expressões, e o linter **nunca** as sinaliza:

<!-- ste-lint: off -->

`pode`, `podem`, `poderia`, `poderiam`, `pode ter`, `talvez`, `possivelmente`, `provavelmente`, `aparentemente`, `em geral`, `às vezes`, `costuma`, `costumam`, `tende a`, `tendem a`, `parece`, `parecem`, `tenta`, `tentam`, `tentar`, `hipótese`, `eventualmente`

<!-- ste-lint: on -->

**Regra de um hedge por afirmação incerta:** às vezes a frase original duvida de dois fatos (por exemplo, se a falha ocorreu **e** qual foi a causa). Ao dividir o período, mantenha um hedge em cada frase.

Exceção documentada: `deveria` gera apenas aviso (`advisory`), porque pode indicar obrigação disfarçada ou expectativa incerta. Cabe à revisão decidir pelo contexto.

## Cobertura do linter vs revisão manual

O script `scripts/ste-lint-pt-br.py` é determinístico e não usa bibliotecas externas nem analisador morfológico completo.

- **Verificado automaticamente (hard):** `semicolon`, `long-sentence`, `gerundismo`, `nominalization`, `officialese`, `marketing-adjective`, `portugles-slang`, `synonym-rotation` (hard em `strict`, advisory em `flavored`), `mixed-address`, `dangling-conjunction`.
- **Verificado automaticamente (advisory):** `passive-voice`, `deveria-modal`, `que-chain`, `de-chain`, `anaphoric-mesmo`, `compound-tense`, `abbreviation`, `imprecise-connective`, `mixed-instruction-form`.
- **Exige revisão manual ou pelo agente:** preservação exata do sentido e da força de hedges, descoberta do agente omitido na voz passiva e ordem condição-antes-da-ação. Também exige revisão a divisão de frases curtas com muitas ideias, a coerência de domínio e a concordância após reescrita.

Um relatório com zero violações significa apenas que os padrões estruturais configurados não encontraram problemas.

## Fontes e referências

- [ASD-STE100 — Site oficial (Issue 9, jan. 2025)](https://www.asd-ste100.org/)
- [ASD Europe — Simplified Technical English](https://www.asd-europe.org/standards-specifications/simplified-technical-english/)
- [ISO 24495-1:2023 — Plain language — Part 1: Governing principles and guidelines](https://www.iso.org/standard/78907.html)
- [ISO/TS 24620-1:2015 — Language resource management — Controlled natural language (CNL)](https://www.iso.org/standard/54911.html)
- [Lei nº 15.263, de 14 de novembro de 2025 — Política Nacional de Linguagem Simples (Brasil)](https://portaldalegislacao.presidencia.gov.br/ccivil_03/_ato2023-2026/2025/lei/l15263.htm)
- [Decreto nº 6.583/2008 — Acordo Ortográfico da Língua Portuguesa (1990)](https://www.planalto.gov.br/ccivil_03/_ato2007-2010/2008/decreto/d6583.htm)
- [Europarl Parallel Corpus v7 (Koehn, 2005 — estatísticas PT–EN)](https://www.statmt.org/europarl/)
- [Unicode CLDR — convenções de localidade `pt-BR`](https://cldr.unicode.org/)
- Repositórios de referência:
  - [danyuchn/asd-ste100-skill](https://github.com/danyuchn/asd-ste100-skill) (skill original em inglês, MIT)
  - [paulschell/asd-ste100-german-skill](https://github.com/paulschell/asd-ste100-german-skill) (adaptação alemã com derivação Europarl)
  - [g4lb/asd-ste100-hebrew-skill](https://github.com/g4lb/asd-ste100-hebrew-skill) (adaptação hebraica com diretivas `ste-lint: off/on` e regra de um hedge por afirmação)
  - [erwinete/asd-ste100-ru](https://github.com/erwinete/asd-ste100-ru) (adaptação russa com `--mode`, `INTEGRATION.md` e corpus de regressão)
  - [anvyxhq/asd-ste100-multilingual](https://github.com/anvyxhq/asd-ste100-multilingual) (guia metodológico multilíngue baseado em corpus e uso real)
