---
name: asd-ste100-pt-br
description: "Reescreve português brasileiro denso, burocrático ou ambíguo em Português Técnico Simplificado (pt-BR), adaptado dos princípios da norma ASD-STE100. Use quando o texto precisa ser lido sem um humano para tirar dúvidas — descrições de ferramentas, mensagens de erro, instruções entre agentes, prompts de sistema, procedimentos e documentação técnica. Gatilhos: STE em português, português técnico simplificado, simplifique este texto, reescreva sem ambiguidade, remova burocratês, simplify this Portuguese, ASD-STE100 pt-BR. Não use para texto literário ou publicitário."
license: MIT
metadata:
  version: 0.1.1
---

# Português Técnico Simplificado (adaptado de ASD-STE100)

ASD-STE100 (Simplified Technical English) é uma norma de linguagem controlada criada pela indústria aeroespacial para evitar erros de leitura em manuais de manutenção. A norma elimina as duas maiores causas de erro de interpretação: palavras com vários sentidos e frases com mais de uma estrutura possível.

> **Aviso importante:** a norma ASD-STE100 define **apenas inglês**. Não existe padrão oficial da ASD em português. Todas as regras deste skill são uma adaptação deste projeto para o **português brasileiro (pt-BR)**. O projeto se inspira em [danyuchn/asd-ste100-skill](https://github.com/danyuchn/asd-ste100-skill) (MIT) e nas adaptações para alemão, hebraico, russo e vietnamita.

O português brasileiro tem fontes próprias de ambiguidade ausentes no inglês. Entre elas estão a voz passiva sintética (`-se`), o gerundismo, o burocratês e as cadeias de `que` ou de `de/do/da`. Também entram o modal `deveria`, o pronome `o mesmo` e verbos em "portuglês". Este skill substitui regras exclusivas do inglês pelas regras que resolvem esses problemas reais em pt-BR.

## Quando usar este skill

- Um texto técnico em pt-BR soa denso, burocrático, vago ou fácil de interpretar mal.
- Um agente de IA, um pipeline de tradução ou um leitor técnico precisa interpretar o texto sem perguntar ao autor.
- Você escreve um prompt de sistema, uma descrição de ferramenta, uma mensagem de erro, uma instrução entre agentes ou um procedimento.
- Você quer uma tabela comparativa com cada regra violada. Peça isso explicitamente — a saída padrão mostra apenas o texto reescrito.

Não use este skill para texto literário, opinativo ou publicitário, onde voz autoral e persuasão fazem parte do objetivo. Não use para texto em inglês (use `asd-ste100`).

## Dois modos

Escolha o modo antes de reescrever. Se o usuário não indicar o modo, deduza pelo tipo de texto. Informe o modo apenas quando o usuário pedir a tabela de regras.

- **Rigoroso (`strict`)**: procedimentos, mensagens de erro, descrições de ferramentas, instruções entre agentes, prompts de sistema e avisos de segurança. Aplica todas as regras abaixo, inclusive limites de frase, consistência verbal e "um termo, um significado".
- **Estilo STE (`flavored`)**: arquivos README, descrições de PR, changelogs e textos explicativos. Aplica as regras estruturais na íntegra e trata as regras lexicais (como rotação de sinônimos) como orientação.

## Dois presets de tamanho de frase

O português usa preposições e artigos em expressões compostas que o inglês empilha sem preposição. Por isso, este skill oferece dois presets de limite de palavras:

- **Padrão pt-BR (`default`)**: até **22 palavras** para instruções e até **27 palavras** para descrições. Dá margem para locuções prepositivas técnicas em português sem aceitar frases longas.
- **Europarl v7 (`europarl`)**: até **20 palavras** para instruções e até **25 palavras** para descrições. Baseado no corpus paralelo Europarl v7 Português–Inglês (49.147.826 palavras em português para 49.216.896 em inglês, razão 0,999), mantendo equivalência direta com os limites 20/25 da ASD-STE100.

Use o preset **Padrão pt-BR** quando o usuário não pedir outro limite. Aplique o preset **Europarl v7** sempre que o usuário pedir "preset Europarl", "limite rigoroso 20/25" ou máxima paridade com a ASD-STE100.

## Opções aceitas no prompt

O usuário pode combinar opções livremente no pedido:

- **Modo**: `modo rigoroso` (`strict`) ou `modo estilo STE` (`flavored`).
- **Preset de tamanho**: `preset padrão` (22/27) ou `preset Europarl` (20/25).
- **Forma verbal de instruções**: `imperativo (você)` ou `infinitivo impessoal`.
- **Formato de saída**: apenas o texto reescrito (padrão) ou tabela antes/depois com cada regra violada.
- **Validação mecânica**: pedir para executar `scripts/ste-lint-pt-br.py` no resultado.

```text
/asd-ste100-pt-br modo rigoroso, preset Europarl (20/25), use infinitivo impessoal e mostre a tabela antes/depois:
<texto>
```

## Escopo e propriedade intelectual

As categorias de regras seguem a ASD-STE100 Issue 9 (janeiro de 2025): 53 regras em 9 seções e um dicionário inglês de cerca de 900 palavras aprovadas. Este repositório **não** reproduz o dicionário oficial da ASD, porque a ASD proíbe redistribuição sem autorização escrita e o dicionário cobre apenas inglês. Em vez de dicionário fechado, este skill aplica o princípio central: escolha a palavra comum mais clara em pt-BR. Repita essa mesma palavra para o mesmo conceito.

Para fontes e derivação histórica (apenas sob consulta), veja `references/regras-de-escrita.md`.

## Regras de reescrita

### Regras estruturais — aplicar integralmente

<!-- ste-lint: off -->

| Regra | Faça | Evite |
|---|---|---|
| Voz ativa | "O agente exclui o arquivo." | "O arquivo foi excluído." / "Exclui-se o arquivo." / "Apagam o arquivo." — use passiva só quando o agente for desconhecido ou irrelevante |
| Uma forma verbal nas instruções | Só imperativo (`você`): "Abra o arquivo. Leia a linha 3." **ou** só infinitivo: "Abrir o arquivo. Ler a linha 3." | Misturar "Abra o arquivo", "Ler a linha 3" e "Deve-se checar" no mesmo documento |
| Um único tratamento | Sempre `você` (padrão pt-BR) ou impessoal sem pronome | Misturar `você`, `tu` e `o senhor` no mesmo texto |
| Uma instrução por frase | "Abra o arquivo. Leia a linha 3." | "Abra o arquivo e leia a linha 3, depois verifique se bate." |
| Tamanho de frase | Padrão: ≤22 palavras (instrução) / ≤27 (descrição). Europarl: ≤20 / ≤25 | Frases longas com várias subordinadas encadeadas |
| Condição antes da ação | "Se o teste falhar, execute o passo 3." | "Execute o passo 3 caso o teste eventualmente venha a falhar." |
| Sem ponto e vírgula (Regra 8.1) | Divida em frases separadas | Qualquer `;` fora de código |
| Sem gerundismo | "O agente verificará o servidor." / "O agente verifica o servidor." | "O agente vai estar verificando o servidor." / "estará enviando" |
| No máximo um `que` relativo por frase | "O agente leu o arquivo. Esse arquivo contém o campo esperado." | "O arquivo que o agente leu que contém o campo que o servidor espera..." |
| Cadeias curtas de `de/do/da` | Até 3 elos: "arquivo de configuração do servidor" | 4+ elos: "a validação da configuração do serviço de fila de tarefas do agente" |
| Sem elipse | Mantenha sujeito, verbo e artigo explícitos | Estilo telegráfico: "Arquivo não salvo, reinício obrigatório." |
| Preservar modalidade (hedges) | "Sua solicitação **pode ter** falhado." permanece assim | Transformar hipótese em fato ("Sua solicitação falhou.") |
| Um hedge por afirmação incerta | "A conexão pode ter falhado. A causa talvez seja a configuração do proxy." | "A conexão pode ter falhado por causa do proxy." (quando a origem duvida da falha e da causa) |
| Parágrafos e listas | Um tema por parágrafo, até 6 frases. Lista vertical para 3+ itens ou condições | Sequência de 4 passos escondida em um único parágrafo |
| Itens de lista completos | Cada item termina sem conjunção pendente | Terminar item de lista com `e`, `ou`, `mas`, `bem como` ou `e/ou` |

<!-- ste-lint: on -->

Quando o texto original misturar imperativo e infinitivo sem preferência clara, escolha uma única forma. Use **imperativo (`você`)** para prompts, guias de software e mensagens de UI. Use **infinitivo impessoal** para checklists operacionais e procedimentos formais.

### Tempos verbais e modais em pt-BR

Use formas simples: **infinitivo**, **imperativo**, **presente do indicativo**, **pretérito perfeito simples** (`recebemos o relatório`) e **futuro do presente** (`o serviço enviará o alerta`). Evite **mais-que-perfeito** (`tinha enviado` / `enviara`) e locuções empilhadas (`pode vir a ter sido alterado`). Mantenha essas formas apenas quando a anterioridade temporal for indispensável ao sentido, e sinalize a escolha.

<!-- ste-lint: off -->

| Expressão | Como tratar em pt-BR |
|---|---|
| `deve` | Obrigação. Manter. |
| `pode`, `poderia`, `talvez`, `possivelmente`, `provavelmente`, `parece`, `tenta` | Possibilidade, incerteza ou tentativa (hedge). **Sempre preservar.** Nunca remover nem fortalecer. |
| `deveria` | Ambíguo. Decida pelo contexto: obrigação → `deve`; recomendação → `recomendamos`; expectativa incerta ("O servidor deveria estar ativo") → mantenha a incerteza como hedge. Se o sentido não estiver claro, mantenha `deveria` e informe em `Mantido como está:`. |
| `não pode` vs `não precisa` | Não trocar um pelo outro: `não pode` indica proibição; `não precisa` indica ausência de obrigação. |
| `tem que` / `há de` / `cumpre` | Substituir por `deve`. |

<!-- ste-lint: on -->

### Regras lexicais — direção geral

<!-- ste-lint: off -->

| Regra | Faça | Evite |
|---|---|---|
| Um termo, um significado | Escolha um verbo e repita sempre (`verificar`, `excluir`, `usar`, `usuário`, `arquivo`) | Alternar `verificar`/`checar`/`conferir`, `excluir`/`remover`/`apagar`, `repositório`/`repo`, `usuário`/`utilizador` (pt-PT) |
| Verbo, não substantivo (Regra 3.7) | "Verifique o log." / "Instale o pacote." / "Inicie o serviço." | "Realize a verificação do log." / "Proceda à instalação." / "Dê início ao serviço." |
| Sem burocratês | "para", "com", "por", "se", "segundo", "porque" | "no âmbito de", "no que tange a", "a fim de", "com o intuito de", "por meio de", "mediante", "outrossim", "haja vista", "consoante" |
| Termos técnicos em inglês (política pragmática) | Mantenha substantivos técnicos consagrados no Brasil (`commit`, `deploy`, `branch`, `pull request`, `log`, `cache`, `endpoint`, `prompt`, `token`, `API`) com consistência; defina termos raros na primeira ocorrência | Alternar inglês e português para o mesmo conceito (`implantação` e `deploy`) no mesmo texto |
| Sem gírias em "portuglês" | "implante", "compile", "registre o commit", "mescle", "inicie", "defina", "depure", "redefina" | "deployar", "buildar", "commitar", "mergear", "startar", "setar", "skipar", "debugar", "printar", "resetar", "dar um push" |
| Sem pronomes e conectivos imprecisos | Repita o substantivo; use `em que` (para não-lugares); use `por`/`com` (para meio) | "exclua o mesmo", "cenário onde", "através do comando", "posto que", "enquanto que" |
| Sem abreviações no texto corrido | Escreva por extenso ou especifique a condição | `etc.`, `ex.`, `p.ex.`, `obs.`, `aprox.`, `cf.`, `qtd.`, `e/ou` |
| Sem adjetivos de marketing | Informe a métrica verificável ("responde em 40 ms") | `robusto`, `inovador`, `revolucionário`, `poderoso`, `intuitivo`, `ultraveloz`, `de ponta`, `sem esforço`, `seamless` |

<!-- ste-lint: on -->

## Lista de verificação rápida

Antes de reescrever, procure estes oito padrões mecânicos:

1. **Rotação de sinônimos**: vários nomes para a mesma coisa (`usuário`/`cliente`/`utilizador`, `repositório`/`repo`, `verificar`/`checar`).
2. **Nominalização**: `realizar`, `efetuar`, `proceder à`, `fazer a`, `dar início` antes de substantivo de ação.
3. **Burocratês**: `no âmbito de`, `a fim de`, `por meio de`, `mediante`, `outrossim`, `haja vista`.
4. **Gerundismo e tempos empilhados**: `vai estar verificando`, `estará enviando`, `pode vir a ter sido`.
5. **Voz passiva e sujeito oculto**: `foi excluído`, `verifica-se`, `deve-se`, `apagam`.
6. **Cadeias longas**: ponto e vírgula, dois ou mais `que` na mesma frase, quatro ou mais `de/do/da` seguidos.
7. **Gírias em "portuglês" e marketing**: `deployar`, `commitar`, `setar`, `robusto`, `inovador`, `intuitivo`.
8. **Inconsistência de comando ou tratamento**: misturar imperativo com infinitivo, ou `você` com `tu`.

## Processo

**Execução enxuta (1 turno por padrão):** todas as regras de reescrita já constam neste arquivo. Em uma reescrita comum, responda diretamente sem ler `references/`, `examples/` nem o código de `scripts/ste-lint-pt-br.py`.

1. Escolha o modo (`strict` ou `flavored`) e o preset de tamanho (`default` 22/27 ou `europarl` 20/25).
2. Leia o texto inteiro uma vez para entender o sentido completo antes de alterar qualquer palavra.
3. Percorra o texto frase por frase e identifique todas as violações usando as tabelas e a lista de verificação acima.
4. Reescreva cada frase sinalizada mantendo o sentido original exato.
   - **Verifique a modalidade antes de finalizar.** Conte as afirmações incertas da origem e mantenha um hedge para cada afirmação incerta ao dividir frases.
   - **Nunca invente fatos.** Não adicione causa, frequência, ator ou restrição ausente no original.
   - **Se o original não cita o ator**, não invente um ator — mantenha a voz passiva e sinalize se necessário.
   - **Se encurtar remover precisão obrigatória** (condição de segurança, exceção, número ou escopo), mantenha a formulação mais longa e registre em `Mantido como está:`.
   - Preserve concordância de gênero e número em pt-BR após cada edição.
5. **Linter opcional:** execute `python3 <diretorio-do-skill>/scripts/ste-lint-pt-br.py` apenas sob pedido do usuário ou em arquivos longos (acima de 500 palavras). Valide somente o rascunho final em uma única chamada. Não pré-valide o texto bruto e não leia o código-fonte do script.
   O linter nunca sinaliza hedges e não verifica preservação de sentido nem ator oculto na voz passiva — faça essas checagens manualmente.
6. Produza a saída no formato abaixo. Se o texto já estiver conforme as regras, informe isso diretamente e não force alterações.

## Formato de saída

**Padrão: apenas o texto reescrito, nada mais.** Não inclua apresentação, anúncio de modo, contagem de erros, resumo de mudanças ou oferta de ajuda no fim.

Há uma única adição permitida. Se o passo 4 manteve de propósito uma frase mais longa ou ambígua (como um `deveria` sem contexto), acrescente uma linha após o texto. Comece essa linha com `Mantido como está:`, indicando o trecho e a precisão preservada. Omita essa linha quando não houver exceções.

**Sob pedido: tabela de regras.** Quando o usuário pedir explicação ("mostre o diff", "quais regras violou", "antes e depois", "explique as mudanças"), retorne esta tabela:

<!-- ste-lint: off -->

```markdown
| Regra violada | Antes | Depois |
|---|---|---|
| Nominalização | "Realize a verificação do log." | "Verifique o log." |
| Gerundismo | "O script vai estar enviando o alerta." | "O script enviará o alerta." |

Modo: Rigoroso (preset padrão 22/27). 2 violações encontradas.
```

<!-- ste-lint: on -->

Logo abaixo da tabela, inclua uma linha `Mantido como está:` caso algum trecho tenha ficado propositalmente sem simplificação.

## Limites

**Este skill faz:**
- Reescreve textos técnicos em pt-BR para frases curtas, ativas e com um significado por palavra.
- Retorna apenas o texto reescrito por padrão e mostra a tabela de regras sob pedido.
- Preserva todos os fatos, condições, números, escopos e a força de cada hedge.
- Sugere glossário em uma linha quando um termo técnico pouco comum precisa permanecer.

**Este skill não faz:**
- Não se apresenta como norma oficial da ASD em português. Não existe ASD-STE100 oficial em português.
- Não reproduz o dicionário oficial de ~900 palavras da ASD-STE100.
- Não simplifica texto literário, criativo ou publicitário.
- Não remove condições de segurança, exceções ou hedges para bater limite de palavras.
- Não transforma "a solicitação pode ter falhado" em "a solicitação falhou".
- Não conserta conteúdo vazio: se o texto não afirma nada concreto, informe isso em vez de polir o vazio.
- Não encurta além da clareza: o objetivo é eliminar ambiguidade, não cortar palavras a qualquer custo.

## Arquivos adicionais

Consulte estes arquivos apenas quando o usuário pedir fontes, exemplos extras ou manutenção do skill — não os leia em reescritas comuns.

- `references/regras-de-escrita.md` — mapeamento completo da ASD-STE100 para pt-BR, derivação dos presets (incluindo Europarl v7), lista de hedges e fontes.
- `examples/antes-depois.md` — exemplos comentados de regras e de saídas reais de agentes em pt-BR.
- `scripts/ste-lint-pt-br.py` — linter determinístico apenas com biblioteca padrão do Python (19 regras, presets `default` e `europarl`, modos `strict` e `flavored`, marcadores `<!-- ste-lint: off/on -->` e `--selftest`).
- `INTEGRATION.md` — bloco opcional para aplicar o núcleo do estilo globalmente em `CLAUDE.md`, `AGENTS.md` ou instruções de sessão.
