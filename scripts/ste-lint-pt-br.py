#!/usr/bin/env python3
"""ste-lint-pt-br: Linter determinístico para Português Técnico Simplificado (pt-BR).

Adaptação não oficial dos princípios da norma ASD-STE100 para português brasileiro.
A ASD-STE100 define apenas inglês; as regras aqui refletem fontes de ambiguidade
próprias do português brasileiro e verificam apenas padrões estruturais, não significado.

Uso:
    python3 scripts/ste-lint-pt-br.py ARQUIVO [ARQUIVO ...]
    printf '%s\\n' 'Realize a verificação do log.' | python3 scripts/ste-lint-pt-br.py
    python3 scripts/ste-lint-pt-br.py --preset europarl --kind instruction manual.md
    python3 scripts/ste-lint-pt-br.py --mode flavored README.pt-BR.md
    python3 scripts/ste-lint-pt-br.py --json --baseline 2 ARQUIVO.md
    python3 scripts/ste-lint-pt-br.py --disable passive-voice,deveria-modal ARQUIVO.md
    python3 scripts/ste-lint-pt-br.py --compare ORIGINAL.md REESCRITA.md [--check-additions]
    python3 scripts/ste-lint-pt-br.py --list-rules
    python3 scripts/ste-lint-pt-br.py --selftest

Códigos de saída:
    0 — violações obrigatórias (hard) <= baseline
    1 — violações obrigatórias (hard) > baseline
    2 — erro de uso (flag inválida, regra desconhecida ou arquivo ilegível)

Avisos ("advisory") nunca alteram o código de saída.
Hedges ("pode", "poderia", "talvez", "possivelmente", "provavelmente", "parece", "tenta")
nunca são sinalizados pelo linter: incerteza faz parte do conteúdo, não do estilo.

Usa apenas a biblioteca padrão do Python (3.10+).
"""

import argparse
from collections import Counter
import json
import re
import sys

HARD = "advisory-free"
ADVISORY = "advisory"

# Presets de limite de palavras por frase:
# - "default": 22 (instruções) / 27 (descrições) — dá folga para locuções prepositivas em pt-BR.
# - "europarl": 20 (instruções) / 25 (descrições) — derivado do corpus paralelo Europarl v7
#   Português–Inglês (49.147.826 palavras em PT / 49.216.896 em EN = razão 0,9986 ≈ 1,00).
LENGTH_PRESETS = {
    "default": {"instruction": 22, "description": 27},
    "europarl": {"instruction": 20, "description": 25},
}

I = re.IGNORECASE

# Substantivos de ação comuns em nominalizações com verbos-suporte em pt-BR.
_ACTION_NOUNS = (
    r"verificação|verificações|validação|validações|análise|análises|"
    r"instalação|instalações|configuração|configurações|atualização|atualizações|"
    r"exclusão|exclusões|remoção|remoções|conexão|conexões|sincronização|sincronizações|"
    r"comparação|comparações|consulta|consultas|busca|buscas|envio|envios|"
    r"leitura|leituras|gravação|gravações|autenticação|autenticações|"
    r"migração|migrações|avaliação|avaliações|correção|correções|revisão|revisões|"
    r"criação|criações|alteração|alterações|modificação|modificações|"
    r"cancelamento|cancelamentos|encerramento|encerramentos|reinicialização|"
    r"monitoramento|processamento|tratamento|carregamento|armazenamento|"
    r"transferência|transferências|publicação|publicações|implantação|implantações|"
    r"execução|execuções"
)

_WEAK_VERB_REALIZAR_EFETUAR = (
    r"realiz(?:ar|a|am|amos|e|em|ou|aram|ei|ado|ada|ados|adas|ando|ará|arão)|"
    r"efetu(?:ar|a|am|amos|e|em|ou|aram|ei|ado|ada|ados|adas|ando|ará|arão)|"
    r"conduz(?:ir|a|am|imos|e|em|iu|iram|ido|ida|idos|idas|indo|irá|irão)|"
    r"promov(?:er|a|am|emos|e|em|eu|eram|ido|ida|idos|idas|endo|erá|erão)"
)

_VERB_FAZER = r"faz(?:er|em|emos|endo|erá|erão)?|faç(?:a|am|o)|fez|fizeram|feito|feita"

_VERB_PROCEDER = r"proced(?:er|a|am|e|em|eu|eram|emos|endo|erá|erão)"

# Palavras terminadas em -ado/-ido que são adjetivos de estado ou substantivos comuns, não voz passiva.
_NON_PASSIVE_EXCLUSIONS = (
    r"válid[oa]s?|inválid[oa]s?|rápid[oa]s?|sólid[oa]s?|líquid[oa]s?|rígid[oa]s?|"
    r"nítid[oa]s?|híbrid[oa]s?|úmid[oa]s?|ácid[oa]s?|lúcid[oa]s?|tímido|estúpido|"
    r"estado|estados|resultado|resultados|dado|dados|lado|lados|modo|modos|"
    r"período|períodos|método|métodos|código|códigos|conteúdo|conteúdos|"
    r"mercado|mercados|certificado|certificados|legado|legados|pedido|pedidos|"
    r"sentido|sentidos|partido|partidos|tecido|tecidos|ruído|ruídos|"
    r"privad[oa]s?|ocupad[oa]s?|interessad[oa]s?|obrigad[oa]s?|adequad[oa]s?|"
    r"inadequad[oa]s?|complicad[oa]s?|sofisticad[oa]s?|dedicad[oa]s?|"
    r"limitad[oa]s?|ilimitad[oa]s?|relacionad[oa]s?|basead[oa]s?|focado|focada|"
    r"parecid[oa]s?|conhecid[oa]s?|desconhecid[oa]s?|permitid[oa]s?|proibid[oa]s?|"
    r"necessári[oa]s?|vazi[oa]s?|pront[oa]s?|abert[oa]s?|fechad[oa]s?"
)

# (rule_id, level, pattern, message)
RULES = [
    (
        "semicolon",
        HARD,
        re.compile(r";"),
        "Ponto e vírgula não é permitido (ASD-STE100 Regra 8.1). Divida em duas frases.",
    ),
    (
        "gerundismo",
        HARD,
        re.compile(
            r"\b(?:vou|vai|vamos|vão|irá|irão|iremos)\s+estar\s+[a-zà-ÿç]+(?:ando|endo|indo)\b"
            r"|\b(?:estarei|estará|estaremos|estarão)\s+[a-zà-ÿç]+(?:ando|endo|indo)\b",
            I,
        ),
        "Gerundismo. Use o futuro simples ou o presente ('verificará' ou 'verifica', não 'vai estar verificando').",
    ),
    (
        "nominalization",
        HARD,
        re.compile(
            r"\b(?:" + _WEAK_VERB_REALIZAR_EFETUAR + r")\s+(?:a|o|as|os|uma|um|umas|uns)?\s*(?:" + _ACTION_NOUNS + r")\b"
            r"|\b(?:" + _VERB_FAZER + r")\s+(?:a|uma)\s+(?:" + _ACTION_NOUNS + r")\b"
            r"|\b(?:" + _VERB_PROCEDER + r")\s+(?:à|ao|às|aos|com\s+a|com\s+o)\s+[a-zà-ÿç]+(?:ção|ções|são|sões|mento|mentos|ância|ência|ise)\b"
            r"|\b(?:dar|dê|dêem|dá|dão|deu|deram|dando|dado)\s+(?:início|continuidade|seguimento|ciência|andamento)\b"
            r"|\b(?:tomar|tome|tomem|toma|tomam|tomou|tomaram)\s+(?:uma\s+|a\s+)?decisão\b"
            r"|\b(?:prestar|preste|prestem|presta|prestam|prestou)\s+(?:assistência|auxílio|esclarecimentos)\b"
            r"|\b(?:levar|leve|leva|levou|levam)\s+a\s+cabo\b",
            I,
        ),
        "Nominalização com verbo-suporte (Regra 3.7). Use o verbo direto: 'verifique', não 'realize a verificação'.",
    ),
    (
        "officialese",
        HARD,
        re.compile(
            r"\b(?:no\s+âmbito\s+d[eoa]s?"
            r"|no\s+que\s+tange\s+a(?:os?|s)?"
            r"|no\s+que\s+diz\s+respeito\s+a(?:os?|s)?"
            r"|a\s+fim\s+de"
            r"|com\s+o\s+intuito\s+de"
            r"|com\s+vistas\s+a(?:os?|s)?"
            r"|por\s+intermédio\s+d[eoa]s?"
            r"|por\s+meio\s+d[eoa]s?"
            r"|mediante"
            r"|outrossim"
            r"|haja\s+vista"
            r"|consoante"
            r"|destarte"
            r"|ademais"
            r"|doravante"
            r"|sobremaneira"
            r"|em\s+face\s+d[eoa]s?"
            r"|diante\s+do\s+exposto"
            r"|visando\s+a(?:os?|s)?"
            r"|tendo\s+em\s+vista"
            r"|em\s+conformidade\s+com"
            r"|a\s+despeito\s+d[eoa]s?"
            r"|na\s+eventualidade\s+d[eoa]s?)\b",
            I,
        ),
        "Burocratês. Substitua por preposição ou conjunção simples ('para', 'com', 'por', 'se', 'segundo', 'porque').",
    ),
    (
        "marketing-adjective",
        HARD,
        re.compile(
            r"\b(?:inovador(?:a|es|as)?|revolucionári[oa]s?|disruptiv[oa]s?|"
            r"robust[oa]s?|poderos[oa]s?|intuitiv[oa]s?|impecáve(?:l|is)|"
            r"extraordinári[oa]s?|incomparáve(?:l|is)|inigualáve(?:l|is)|"
            r"ultraveloz(?:es)?|super[-\s]?rápid[oa]s?|de\s+ponta|estado\s+da\s+arte|"
            r"sem\s+esforço|de\s+forma\s+fluida|de\s+maneira\s+fluida|sem\s+costuras|"
            r"seamless(?:ly)?|cutting-edge|world-class|game-chang(?:ing|er))\b",
            I,
        ),
        "Adjetivo de marketing. Exclua ou substitua por uma métrica verificável.",
    ),
    (
        "portugles-slang",
        HARD,
        re.compile(
            r"\b(?:"
            r"deploy(?:ar|a|am|amos|ando|ad[oa]s?|e|em|ei|ou|aram|ará|arão)"
            r"|build(?:ar|a|am|amos|ando|ad[oa]s?|e|em|ei|ou|aram|ará|arão)"
            r"|comm?it(?:ar|a|am|amos|ando|ad[oa]s?|e|em|ei|ou|aram|ará|arão)"
            r"|merge(?:ar|ia|iam|amos|ando|ad[oa]s?|ie|iem|ei|ou|aram|ará|arão)"
            r"|start(?:ar|a|am|amos|ando|ad[oa]s?|e|em|ei|ou|aram|ará|arão)"
            r"|stop(?:ar|a|am|amos|ando|ad[oa]s?|e|em|ei|ou|aram|ará|arão)"
            r"|set(?:ar|am|amos|ando|ad[oa]s?|ei|ou|aram|ará|arão)"
            r"|skipp?(?:ar|a|am|amos|ando|ad[oa]s?|e|em|ei|ou|aram|ará|arão)"
            r"|debugg?(?:ar|a|am|amos|ando|ad[oa]s?|ue|uem|uei|ou|aram|ará|arão)"
            r"|trigger(?:ar|a|am|amos|ando|ad[oa]s?|e|em|ei|ou|aram|ará|arão)"
            r"|print(?:ar|a|am|amos|ando|ad[oa]s?|e|em|ei|ou|aram|ará|arão)"
            r"|kick?(?:ar|a|am|amos|ando|ad[oa]s?|ue|uem|uei|ou|aram|ará|arão)"
            r"|push(?:ar|a|am|amos|ando|ad[oa]s?|e|em|ei|ou|aram|ará|arão)"
            r"|pull(?:ar|a|am|amos|ando|ad[oa]s?|e|em|ei|ou|aram|ará|arão)"
            r"|(?:up|down)load(?:ar|a|am|amos|ando|ad[oa]s?|e|em|ei|ou|aram|ará|arão)"
            r"|mock(?:ar|a|am|amos|ando|ad[oa]s?|ue|uem|uei|ou|aram|ará|arão)"
            r"|parse(?:ar|ia|iam|amos|ando|ad[oa]s?|ie|iem|ei|ou|aram|ará|arão)"
            r"|reset(?:ar|a|am|amos|ando|ad[oa]s?|e|em|ei|ou|aram|ará|arão)"
            r"|dar\s+(?:um\s+)?(?:ping|deploy|commit|merge|push|pull|build|start|stop|skip|approve|revert|rollback|print)"
            r")\b",
            I,
        ),
        "Verbo de gíria em 'portuglês'. Use um verbo padrão em português ('implantar', 'compilar', 'iniciar', 'definir', 'redefinir').",
    ),
    (
        "passive-voice",
        ADVISORY,
        re.compile(
            r"\b(?:foi|foram|será|serão|seja|sejam|sido|sendo)\s+"
            r"(?!(?:" + _NON_PASSIVE_EXCLUSIONS + r")\b)"
            r"(?:[a-zà-ÿç]+(?:ad[oa]s?|[ií]d[oa]s?)|feit[oa]s?|escrit[oa]s?|vist[oa]s?|post[oa]s?|entregues?)\b"
            r"|\b(?:é|são)\s+(?!(?:" + _NON_PASSIVE_EXCLUSIONS + r")\b)"
            r"(?:[a-zà-ÿç]{3,}(?:ad[oa]s?|[ií]d[oa]s?)|feit[oa]s?|escrit[oa]s?|vist[oa]s?|post[oa]s?)\s+pel[oa]s?\b"
            r"|\b(?:deve|devem|pode|podem|recomenda|verifica|verificam|executa|executam|"
            r"cria|criam|exclui|excluem|remove|removem|apaga|apagam|envia|enviam|"
            r"inicia|iniciam|altera|alteram|atualiza|atualizam|usa|usam|utiliza|utilizam|"
            r"espera|observa|nota|trata)-se\b",
            I,
        ),
        "Possível voz passiva ou sujeito indeterminado ('-se'). Nomeie o agente e use voz ativa quando o agente for conhecido.",
    ),
    (
        "deveria-modal",
        ADVISORY,
        re.compile(r"\bdeveria(?:m|mos)?\b", I),
        "'deveria' é ambíguo entre obrigação ('deve'), recomendação ('recomendamos') e expectativa. Se for expectativa, mantenha como hedge sem virar afirmação.",
    ),
    (
        "anaphoric-mesmo",
        ADVISORY,
        re.compile(
            r"\b(?:o\s+mesmo|a\s+mesma|os\s+mesmos|as\s+mesmas)"
            r"(?=\s*[,.;:!?)]|\s+(?:é|são|foi|foram|deve|devem|deveria|deveriam|"
            r"pode|podem|poderia|poderiam|está|estão|será|serão|vai|vão|tem|têm|"
            r"precisa|precisam|retorna|contém|possui|não|e|ou|para|com|sem|em)\b|\s*$)",
            I,
        ),
        "'o mesmo / a mesma' usado como pronome. Repita o substantivo ou use 'ele / ela / esse <substantivo>'.",
    ),
    (
        "compound-tense",
        ADVISORY,
        re.compile(
            r"\b(?:tinha|tinham|tínhamos|havia|haviam|havíamos)\s+"
            r"(?:[a-zà-ÿç]+(?:ado|[ií]do)|feito|escrito|aberto|visto|posto)\b"
            r"|\b(?:pode|podem|deve|devem)\s+vir\s+a\b",
            I,
        ),
        "Tempo composto ou locução verbal empilhada. Prefira presente, pretérito perfeito simples ou futuro simples, salvo quando a nuance for necessária.",
    ),
    (
        "abbreviation",
        ADVISORY,
        re.compile(
            r"\b(?:etc|obs|aprox|qtd|resp|cf)\."
            r"|\bp\.\s?ex\."
            r"|(?<!\w)ex\."
            r"|\be/ou\b",
            I,
        ),
        "Abreviação ou 'e/ou' no texto corrido. Escreva por extenso ou deixe a condição explícita.",
    ),
    (
        "imprecise-connective",
        ADVISORY,
        re.compile(
            r"\batravés\s+d[eoa]s?\b"
            r"|\benquanto\s+que\b"
            r"|\bposto\s+que\b"
            r"|\bmalgrado\b"
            r"|\b(?:caso|casos|cenário|cenários|situação|situações|momento|momentos|"
            r"processo|processos|etapa|etapas|contexto|contextos|problema|problemas|"
            r"erro|erros|falha|falhas)\s+onde\b",
            I,
        ),
        "Conectivo impreciso em pt-BR. Use 'por'/'com' (em vez de 'através de'), 'em que' (para não-lugares) e 'embora'/'porque' de forma explícita.",
    ),
    (
        "de-chain",
        ADVISORY,
        re.compile(
            r"(?:\b(?:de|do|da|dos|das)\s+(?:[a-zà-ÿç0-9-]+\s+){1,2}){3}"
            r"\b(?:de|do|da|dos|das)\s+[a-zà-ÿç0-9-]+\b",
            I,
        ),
        "Cadeia longa de preposições 'de/do/da' (4+ elos). Reestruture com verbo ou divida a frase.",
    ),
]

# Rotação de sinônimos (um termo para um conceito no mesmo arquivo).
# Conceitos distintos como erro / falha / defeito ficam propositalmente fora.
SYNONYM_GROUPS = [
    (
        "verificar",
        [
            r"\b(?:verific(?:ar|a|am|amos|ando|ad[oa]s?|o|ou|aram|ará|arão)|verifiqu(?:e|em|ei))\b",
            r"\b(?:chec(?:ar|a|am|amos|ando|ad[oa]s?|o|ou|aram|ará|arão)|chequ(?:e|em|ei))\b",
            r"\b(?:confer(?:ir|e|em|imos|indo|id[oa]s?|iu|iram|irá|irão)|confir(?:o|a|am))\b",
            r"\baverigu(?:ar|a|am|amos|ando|ad[oa]s?|e|em|ou|aram)\b",
        ],
    ),
    (
        "excluir",
        [
            r"\bexclu(?:ir|i|em|ímos|imos|indo|íd[oa]s?|a|am|iu|íram|irá|irão)\b",
            r"\bremov(?:er|e|em|emos|endo|id[oa]s?|a|am|eu|eram|erá|erão)\b",
            r"\b(?:apag(?:ar|a|am|amos|ando|ad[oa]s?|o|ou|aram|ará|arão)|apagu(?:e|em|ei))\b",
            r"\bdelet(?:ar|a|am|amos|ando|ad[oa]s?|e|em|ei|ou|aram|ará|arão)\b",
        ],
    ),
    (
        "iniciar",
        [
            r"\binici(?:ar|a|am|amos|ando|ad[oa]s?|e|em|ei|ou|aram|ará|arão)\b",
            r"\bcome(?:çar|ça|çam|çamos|çando|çad[oa]s?|çou|çaram|çará|çarão|ce|cem|cei)\b",
        ],
    ),
    (
        "exibir",
        [
            r"\bexib(?:ir|e|em|imos|indo|id[oa]s?|a|am|iu|iram|irá|irão)\b",
            r"\bmostr(?:ar|a|am|amos|ando|ad[oa]s?|e|em|ei|ou|aram|ará|arão)\b",
        ],
    ),
    (
        "usar",
        [
            r"\bus(?:ar|a|am|amos|ando|ad[oa]s?|e|em|ei|ou|aram|ará|arão)\b",
            r"\butiliz(?:ar|a|am|amos|ando|ad[oa]s?|e|em|ei|ou|aram|ará|arão)\b",
            r"\b(?:empreg(?:ar|a|am|amos|ando|ad[oa]s?|ou|aram|ará|arão)|empregu(?:e|em|ei))\b",
        ],
    ),
    (
        "corrigir",
        [
            r"\b(?:corrig(?:ir|e|em|imos|indo|id[oa]s?|iu|iram|irá|irão)|corrij(?:a|am|o))\b",
            r"\bconsert(?:ar|a|am|amos|ando|ad[oa]s?|e|em|ei|ou|aram|ará|arão)\b",
            r"\brepar(?:ar|a|am|amos|ando|ad[oa]s?|e|em|ei|ou|aram|ará|arão)\b",
        ],
    ),
    (
        "enviar",
        [
            r"\benvi(?:ar|a|am|amos|ando|ad[oa]s?|e|em|ei|ou|aram|ará|arão)\b",
            r"\btransmit(?:ir|e|em|imos|indo|id[oa]s?|a|am|iu|iram|irá|irão)\b",
            r"\bencaminh(?:ar|a|am|amos|ando|ad[oa]s?|e|em|ei|ou|aram|ará|arão)\b",
        ],
    ),
    (
        "alterar",
        [
            r"\balter(?:ar|a|am|amos|ando|ad[oa]s?|e|em|ei|ou|aram|ará|arão)\b",
            r"\b(?:modific(?:ar|a|am|amos|ando|ad[oa]s?|ou|aram|ará|arão)|modifiqu(?:e|em|ei))\b",
            r"\bmud(?:ar|a|am|amos|ando|ad[oa]s?|e|em|ei|ou|aram|ará|arão)\b",
        ],
    ),
    (
        "usuário",
        [
            r"\busuári[oa]s?\b",
            r"\butilizador(?:a|es|as)?\b",
        ],
    ),
    (
        "diretório",
        [
            r"\bdiretórios?\b",
            r"\bpastas?\b",
        ],
    ),
    (
        "repositório",
        [
            r"\brepositórios?\b",
            r"\brepos?\b",
        ],
    ),
    (
        "arquivo",
        [
            r"\barquivos?\b",
            r"\bficheiros?\b",
        ],
    ),
]
SYNONYM_GROUPS = [(name, [re.compile(p, I) for p in pats]) for name, pats in SYNONYM_GROUPS]

# Verbos procedurais comuns para detectar mistura de imperativo (você) e infinitivo em itens de lista.
_IMPERATIVE_STARTERS = re.compile(
    r"^(?:Abra|Feche|Leia|Escreva|Execute|Rode|Verifique|Valide|Configure|Instale|"
    r"Atualize|Crie|Exclua|Remova|Apague|Copie|Mova|Salve|Envie|Inicie|Pare|Reinicie|"
    r"Conecte|Desconecte|Ative|Desative|Adicione|Altere|Substitua|Defina|Informe|"
    r"Selecione|Escolha|Clique|Pressione|Digite|Cole|Baixe|Carregue|Exporte|Importe|"
    r"Revise|Teste|Confirme|Use|Mantenha|Evite|Divida|Reescreva|Adapte)\b"
)
_INFINITIVE_STARTERS = re.compile(
    r"^(?:Abrir|Fechar|Ler|Escrever|Executar|Rodar|Verificar|Validar|Configurar|Instalar|"
    r"Atualizar|Criar|Excluir|Remover|Apagar|Copiar|Mover|Salvar|Enviar|Iniciar|Parar|Reiniciar|"
    r"Conectar|Desconectar|Ativar|Desativar|Adicionar|Alterar|Substituir|Definir|Informar|"
    r"Selecionar|Escolher|Clicar|Pressionar|Digitar|Colar|Baixar|Carregar|Exportar|Importar|"
    r"Revisar|Testar|Confirmar|Usar|Manter|Evitar|Dividir|Reescrever|Adaptar)\b"
)

ADDRESS_VOCE = re.compile(r"\bvocês?\b", I)
ADDRESS_TU = re.compile(r"\b(?:tu|teu|tua|teus|tuas|contigo)\b", I)
ADDRESS_SENHOR = re.compile(r"\b(?:o\s+senhor|a\s+senhora|os\s+senhores|as\s+senhoras)\b", I)

DANGLING = re.compile(r"(?:\b(?:e|ou|mas|bem\s+como|assim\s+como)|\be/ou)\s*$", I)

QUE_TOKEN = re.compile(r"(?<!\bdo\s)(?<!\bda\s)\bque\b", I)

STRUCTURAL_RULE_IDS = {
    "long-sentence",
    "synonym-rotation",
    "mixed-address",
    "dangling-conjunction",
    "que-chain",
    "mixed-instruction-form",
}
ALL_RULE_IDS = {r[0] for r in RULES} | STRUCTURAL_RULE_IDS
FIDELITY_RULE_IDS = {
    "fidelity-number",
    "fidelity-code",
    "fidelity-url",
    "fidelity-quote",
    "fidelity-bound",
    "fidelity-direction",
    "fidelity-certainty",
    "fidelity-condition",
    "fidelity-negation",
}
VALID_DISABLE_IDS = ALL_RULE_IDS | FIDELITY_RULE_IDS

RULE_DESCRIPTIONS = {
    r[0]: (r[1], r[3]) for r in RULES
}
RULE_DESCRIPTIONS.update(
    {
        "long-sentence": (HARD, "Frase acima do limite de palavras do preset/modo selecionado."),
        "synonym-rotation": (
            HARD,
            "Uso de sinônimos diferentes para o mesmo conceito no mesmo arquivo (advisory no modo flavored).",
        ),
        "mixed-address": (HARD, "Mistura de formas de tratamento ('você', 'tu', 'o senhor') no mesmo arquivo."),
        "dangling-conjunction": (HARD, "Item de lista terminado em conjunção ('e', 'ou', 'mas', 'bem como', 'e/ou')."),
        "que-chain": (ADVISORY, "Duas ou mais ocorrências de 'que' na mesma frase (excluindo 'do que')."),
        "mixed-instruction-form": (
            ADVISORY,
            "Mistura de itens de lista em imperativo ('Abra') e infinitivo ('Abrir') no mesmo arquivo.",
        ),
    }
)

# Abreviações que terminam em ponto e não encerram frase.
ABBREVIATIONS = {
    "sr.", "sra.", "sras.", "srs.", "dr.", "dra.", "dras.", "drs.", "prof.", "profa.",
    "art.", "inc.", "par.", "nº.", "n.", "no.", "fig.", "cap.", "pág.", "pag.", "pp.",
    "p.", "v.", "vol.", "ed.", "tel.", "cep.", "min.", "máx.", "max.", "etc.", "ex.",
    "p.ex.", "obs.", "aprox.", "cf.", "qtd.", "resp.", "vs.", "ltda.", "s.a.",
}

LINT_OFF = re.compile(r"<!--\s*ste-lint:\s*off\s*-->", I)
LINT_ON = re.compile(r"<!--\s*ste-lint:\s*on\s*-->", I)
FENCE = re.compile(r"^\s*(`{3,}|~{3,})")
LIST_MARKER = re.compile(r"^(\s{0,3})([-*+]|\d+[.)])\s+")
HEADING = re.compile(r"^\s{0,3}#{1,6}\s+")
TABLE_SEP = re.compile(r"^[\s|:\-]+$")
GITHUB_ALERT = re.compile(r"^\s*\[!(?:note|tip|important|warning|caution)\]\s*$", I)
INLINE_CODE = re.compile(r"(`+)(?:(?!\1)[^`\n]|`(?!\1))*?\1")
URL = re.compile(r"https?://[^\s)>]+|www\.[^\s)>]+")
HTML_COMMENT = re.compile(r"<!--.*?-->")
GUILLEMET_QUOTE = re.compile(r"«[^»\n]*»")
MD_LINK_TARGET = re.compile(r"\]\([^)\s]*\)")
SENT_END = re.compile(r"[.!?]+[\"'»«“”)\]*_]*(?=\s|$)")
WORD = re.compile(r"\S+")
HAS_ALNUM = re.compile(r"[0-9A-Za-zÀ-ÖØ-öø-ÿ]")


def _blank(match):
    return " " * len(match.group(0))


def _mask(line):
    """Mascara código, comentários HTML, URLs e citações mantendo colunas idênticas."""
    line = HTML_COMMENT.sub(_blank, line)
    line = INLINE_CODE.sub(_blank, line)
    line = GUILLEMET_QUOTE.sub(lambda m: "C" + " " * (len(m.group(0)) - 1), line)
    line = MD_LINK_TARGET.sub(lambda m: "]" + " " * (len(m.group(0)) - 1), line)
    line = URL.sub(lambda m: "U" + " " * (len(m.group(0)) - 1), line)
    return line


class Block:
    """Bloco contínuo de prosa com mapeamento offset -> (linha, coluna)."""

    def __init__(self, kind):
        self.kind = kind  # "para", "item", "heading", "cell"
        self.text = ""
        self.spans = []  # (offset_no_texto, lineno, col_na_linha)
        self.last_line = None

    def add(self, piece, lineno, col):
        if self.text:
            self.text += " "
        self.spans.append((len(self.text), lineno, col))
        self.text += piece
        self.last_line = lineno

    def where(self, offset):
        cur = self.spans[0]
        for span in self.spans:
            if span[0] <= offset:
                cur = span
            else:
                break
        return cur[1], cur[2] + (offset - cur[0]) + 1


def _blocks(text):
    lines = text.split("\n")
    blocks = []
    cur = None
    fence = None
    lint_disabled = False
    start = 0

    if lines and lines[0].strip() == "---":
        for j in range(1, len(lines)):
            if lines[j].strip() == "---":
                start = j + 1
                break

    def close():
        nonlocal cur
        if cur is not None and cur.text.strip():
            blocks.append(cur)
        cur = None

    item_indent = None
    for idx in range(start, len(lines)):
        lineno = idx + 1
        raw = lines[idx]

        fm = FENCE.match(raw)
        if fence:
            if fm and fm.group(1)[0] == fence[0] and len(fm.group(1)) >= len(fence):
                fence = None
            continue
        if fm:
            close()
            fence = fm.group(1)
            continue

        if LINT_OFF.search(raw):
            close()
            lint_disabled = True
            if LINT_ON.search(raw) and LINT_ON.search(raw).start() > LINT_OFF.search(raw).start():
                lint_disabled = False
            continue
        if LINT_ON.search(raw):
            lint_disabled = False
            continue
        if lint_disabled:
            continue

        line = _mask(raw)
        bq = re.match(r"^(\s*(?:>\s?)+)", line)
        if bq:
            line = " " * len(bq.group(1)) + line[len(bq.group(1)):]
            if GITHUB_ALERT.match(line):
                close()
                continue

        if not line.strip():
            close()
            item_indent = None
            continue

        if re.match(r"^\s{0,3}(?:[-*_]\s*){3,}$", line):
            close()
            continue

        if HEADING.match(line):
            close()
            m = HEADING.match(line)
            h = Block("heading")
            h.add(line[m.end():].rstrip(), lineno, m.end())
            blocks.append(h)
            continue

        if line.lstrip().startswith("|"):
            close()
            if TABLE_SEP.match(line.strip()) and "-" in line:
                continue
            pos = line.index("|") + 1
            for cell in line[pos:].split("|"):
                stripped = cell.strip()
                if stripped and not re.fullmatch(r":?-{2,}:?", stripped):
                    b = Block("cell")
                    b.add(stripped, lineno, pos + cell.index(stripped))
                    blocks.append(b)
                pos += len(cell) + 1
            continue

        lm = LIST_MARKER.match(line)
        if lm:
            close()
            cur = Block("item")
            item_indent = lm.end()
            cur.add(line[lm.end():].rstrip(), lineno, lm.end())
            continue

        if cur is None:
            cur = Block("para")
        indent = len(line) - len(line.lstrip())
        if cur.kind == "item" and item_indent is not None and indent < 2 and not bq:
            close()
            cur = Block("para")
            item_indent = None
        cur.add(line.strip(), lineno, indent)

    close()
    return blocks


def _sentences(text):
    """Retorna lista de (start, end) por frase sem quebrar em abreviações comuns."""
    out = []
    start = 0
    for m in SENT_END.finditer(text):
        before = text[start:m.start() + 1]
        tokens = before.split()
        last = tokens[-1].strip("\"'»«“”()[]*_").lower() if tokens else ""
        if m.group(0).startswith(".") and (
            last in ABBREVIATIONS
            or re.fullmatch(r"\d+\.", last)
            or re.fullmatch(r"[a-zà-ÿ]\.", last)
            or re.fullmatch(r"(?:[a-z]\.){2,}", last)
        ):
            continue
        out.append((start, m.end()))
        start = m.end()
    if text[start:].strip():
        out.append((start, len(text)))
    return out


def count_words(text):
    """Conta tokens separados por espaço que contenham ao menos uma letra ou dígito."""
    return sum(1 for w in WORD.findall(text) if HAS_ALNUM.search(w))


def _finding(filename, lineno, col, rule, level, message, match):
    return {
        "file": filename,
        "line": lineno,
        "col": col,
        "rule": rule,
        "level": level,
        "message": message,
        "match": match,
    }


def resolve_max_words(preset="default", kind="description", max_words=None):
    if max_words is not None:
        return max_words
    return LENGTH_PRESETS[preset][kind]


def lint(
    text,
    filename="<stdin>",
    max_words=None,
    preset="default",
    kind="description",
    mode="strict",
    disabled=frozenset(),
):
    effective_max = resolve_max_words(preset=preset, kind=kind, max_words=max_words)
    findings = []
    words_total = 0
    blocks = _blocks(text)
    first_hit = {}
    addr_hits = {}
    imp_item = None
    inf_item = None

    for b in blocks:
        words_total += count_words(b.text)

        for s, e in _sentences(b.text):
            sent = b.text[s:e]
            n = count_words(sent)
            if n > effective_max and b.kind != "heading":
                ln, col = b.where(s + len(sent) - len(sent.lstrip()))
                findings.append(
                    _finding(
                        filename,
                        ln,
                        col,
                        "long-sentence",
                        HARD,
                        f"Frase com {n} palavras (limite {effective_max}). Divida em frases menores.",
                        sent.strip()[:70],
                    )
                )
            ques = list(QUE_TOKEN.finditer(sent))
            if len(ques) >= 2 and b.kind != "heading":
                ln, col = b.where(s + ques[1].start())
                findings.append(
                    _finding(
                        filename,
                        ln,
                        col,
                        "que-chain",
                        ADVISORY,
                        f"Cadeia de 'que' ({len(ques)} ocorrências na mesma frase). Quebre em frases curtas.",
                        sent.strip()[:70],
                    )
                )

        for rule, level, pat, msg in RULES:
            for m in pat.finditer(b.text):
                ln, col = b.where(m.start())
                findings.append(_finding(filename, ln, col, rule, level, msg, m.group(0)))

        for gi, (_, pats) in enumerate(SYNONYM_GROUPS):
            for pi, pat in enumerate(pats):
                m = pat.search(b.text)
                if m and (gi, pi) not in first_hit:
                    first_hit[(gi, pi)] = (b, m.start(), m.group(0))

        for label, pat in (("você", ADDRESS_VOCE), ("tu", ADDRESS_TU), ("o senhor", ADDRESS_SENHOR)):
            if label not in addr_hits:
                m = pat.search(b.text)
                if m:
                    addr_hits[label] = (b, m.start(), m.group(0))

        if b.kind == "item":
            m = DANGLING.search(b.text)
            if m:
                ln, col = b.where(m.start())
                findings.append(
                    _finding(
                        filename,
                        ln,
                        col,
                        "dangling-conjunction",
                        HARD,
                        "Item de lista termina com conjunção. Remova a conjunção final ou feche o item como frase completa.",
                        m.group(0),
                    )
                )
            stripped = b.text.lstrip()
            lead = len(b.text) - len(stripped)
            if imp_item is None and _IMPERATIVE_STARTERS.match(stripped):
                imp_item = (b, lead, _IMPERATIVE_STARTERS.match(stripped).group(0))
            elif inf_item is None and _INFINITIVE_STARTERS.match(stripped):
                inf_item = (b, lead, _INFINITIVE_STARTERS.match(stripped).group(0))

    syn_level = ADVISORY if mode == "flavored" else HARD
    for gi, (name, pats) in enumerate(SYNONYM_GROUPS):
        hits = sorted(
            ((first_hit[(gi, pi)], pi) for pi in range(len(pats)) if (gi, pi) in first_hit),
            key=lambda h: h[0][0].where(h[0][1]),
        )
        if len(hits) >= 2:
            (b, off, word), _ = hits[1]
            ln, col = b.where(off)
            used = ", ".join(h[0][2] for h in hits)
            findings.append(
                _finding(
                    filename,
                    ln,
                    col,
                    "synonym-rotation",
                    syn_level,
                    f"Sinônimos alternados para '{name}' ({used}). Use sempre o mesmo termo.",
                    word,
                )
            )

    if len(addr_hits) >= 2:
        ordered = sorted(addr_hits.items(), key=lambda kv: kv[1][0].where(kv[1][1]))
        first_label = ordered[0][0]
        second_label, (b, off, word) = ordered[1]
        ln, col = b.where(off)
        findings.append(
            _finding(
                filename,
                ln,
                col,
                "mixed-address",
                HARD,
                f"Mistura de tratamento ('{first_label}' e '{second_label}') no mesmo texto. Mantenha um único tratamento.",
                word,
            )
        )

    if imp_item and inf_item:
        first_pos = imp_item[0].where(imp_item[1])
        second_pos = inf_item[0].where(inf_item[1])
        target = inf_item if second_pos > first_pos else imp_item
        ln, col = target[0].where(target[1])
        findings.append(
            _finding(
                filename,
                ln,
                col,
                "mixed-instruction-form",
                ADVISORY,
                f"Mistura de imperativo ('{imp_item[2]}') e infinitivo ('{inf_item[2]}') em itens de lista. Use uma forma consistente.",
                target[2],
            )
        )

    findings = [f for f in findings if f["rule"] not in disabled]
    findings.sort(key=lambda f: (f["file"], f["line"], f["col"], f["rule"]))
    return findings, words_total


def selftest():
    """Verifica detecção positiva, falsos positivos, presets, modos e preservação de hedges."""
    # 1. Hedges NUNCA devem ser sinalizados (0 achados).
    hedge_samples = [
        "Sua solicitação pode ter falhado. A causa talvez seja um formato inválido.",
        "O servidor possivelmente rejeitou a conexão. Provavelmente o token expirou.",
        "O processo pode estar processando a fila agora. Em geral, o sistema tenta novamente.",
        "Aparentemente, uma versão antiga do cliente causa essa diferença. Às vezes, o cache parece desatualizado.",
        "A ferramenta tenta sincronizar o estado entre os servidores configurados.",
    ]
    for sample in hedge_samples:
        found, _ = lint(sample)
        assert not found, f"Hedge sinalizado indevidamente em {sample!r}: {found}"

    # 2. Falsos positivos comuns em português técnico NÃO devem disparar.
    clean_samples = [
        "Abra o arquivo e execute o comando. O formato é válido e o resultado é rápido.",
        "O sistema usa sete portas e exibe uma seta azul ao lado do commit.",
        "Faça o deploy da branch principal e consulte o log no mesmo arquivo.",
        "O serviço cria um backup no diretório configurado. Verifique o estado da API.",
        "O valor é maior do que 10. O agente valida o JSON e verifica o status.",
        "<!-- ste-lint: off -->\nRealize a verificação; vai estar enviando.\n<!-- ste-lint: on -->\nAbra o arquivo.",
        "```python\n# Realize a verificação; vai estar enviando.\n```\nExecute o teste.",
        "Consulte https://example.com/deployar/no_ambito_de;teste para detalhes.",
    ]
    for sample in clean_samples:
        found, _ = lint(sample)
        assert not found, f"Falso positivo em {sample!r}: {found}"

    # 3. Detecção positiva de cada regra automática.
    expected_rules = [
        ("Abra o arquivo; leia a linha 3.", "semicolon"),
        ("O agente vai estar verificando o servidor amanhã.", "gerundismo"),
        ("O script estará enviando o relatório.", "gerundismo"),
        ("Realize a verificação do arquivo de log.", "nominalization"),
        ("O serviço procede à instalação do pacote.", "nominalization"),
        ("No âmbito do projeto, envie o arquivo.", "officialese"),
        ("A ferramenta robusta oferece uma integração inovadora.", "marketing-adjective"),
        ("Não precisa deployar nem commitar agora.", "portugles-slang"),
        ("Verifique o log. Depois confira o resultado.", "synonym-rotation"),
        ("Você abre o arquivo. Tu salvas o resultado.", "mixed-address"),
        ("- Abra o arquivo e\n- Leia a linha 3.", "dangling-conjunction"),
        ("O arquivo foi excluído pelo agente.", "passive-voice"),
        ("Deve-se testar a conexão antes.", "passive-voice"),
        ("O serviço deveria responder em dois segundos.", "deveria-modal"),
        ("Verifique o arquivo e apague o mesmo.", "anaphoric-mesmo"),
        ("O cliente tinha enviado a mensagem antes.", "compound-tense"),
        ("Envie os logs, métricas, etc. para análise.", "abbreviation"),
        ("Envie os dados através do canal seguro.", "imprecise-connective"),
        ("No cenário onde o token expira, pare.", "imprecise-connective"),
        ("O arquivo que o agente leu contém o campo que o servidor espera.", "que-chain"),
        ("A validação da configuração do serviço de fila de tarefas do agente falhou.", "de-chain"),
        ("- Abra o arquivo.\n- Verificar a linha 3.", "mixed-instruction-form"),
    ]
    for text, rule in expected_rules:
        found, _ = lint(text)
        rules_hit = {f["rule"] for f in found}
        assert rule in rules_hit, f"Regra '{rule}' não disparou em {text!r}. Disparadas: {rules_hit}"

    # 4. Presets de comprimento (default 27 vs europarl 25; instruction 22 vs 20).
    sent_26 = " ".join(["palavra"] * 26) + "."
    found_def, _ = lint(sent_26, preset="default", kind="description")
    found_eur, _ = lint(sent_26, preset="europarl", kind="description")
    assert not any(f["rule"] == "long-sentence" for f in found_def), "26 palavras deve passar no preset default (27)"
    assert any(f["rule"] == "long-sentence" for f in found_eur), "26 palavras deve falhar no preset europarl (25)"

    sent_21 = " ".join(["palavra"] * 21) + "."
    found_def_i, _ = lint(sent_21, preset="default", kind="instruction")
    found_eur_i, _ = lint(sent_21, preset="europarl", kind="instruction")
    assert not any(f["rule"] == "long-sentence" for f in found_def_i), "21 palavras deve passar em default instruction (22)"
    assert any(f["rule"] == "long-sentence" for f in found_eur_i), "21 palavras deve falhar em europarl instruction (20)"

    # 5. Modo flavored rebaixa synonym-rotation para advisory.
    syn_text = "Verifique o arquivo. Depois cheque o resultado."
    strict_hits, _ = lint(syn_text, mode="strict")
    flav_hits, _ = lint(syn_text, mode="flavored")
    assert any(f["rule"] == "synonym-rotation" and f["level"] == HARD for f in strict_hits)
    assert any(f["rule"] == "synonym-rotation" and f["level"] == ADVISORY for f in flav_hits)

    # 6. Modo --compare detecta perda de limites, inversão de direção, hedges, código e adições.
    c_orig = "Reenvie no máximo 3 vezes com `--strict` se a API falhar. A fila pode atrasar."
    c_bad = "Reenvie 3 vezes. A fila atrasou."
    c_rules = {f["rule"] for f in compare_texts(c_orig, c_bad)}
    assert {"fidelity-bound", "fidelity-code", "fidelity-condition", "fidelity-certainty"} <= c_rules, c_rules

    flip_rules = {f["rule"] for f in compare_texts("Envie no máximo 3 lotes (p < 0.05).", "Envie pelo menos 3 lotes (p > 0.05).")}
    assert "fidelity-direction" in flip_rules, flip_rules

    # Passiva sintética ('tenta-se') não conta como condicional 'se'.
    assert compare_texts("Tenta-se reenviar no máximo 3 vezes.", "O serviço tenta reenviar no máximo 3 vezes.") == []

    add_rules = {f["rule"] for f in compare_texts("O serviço responde rápido.", "O serviço responde em 40 ms.", check_additions=True)}
    assert "fidelity-number" in add_rules, add_rules

    print("selftest: OK (todas as verificações passaram)")


# --- Modo --compare (verificação mecânica de fidelidade entre original e reescrita) ---

_CMP_NUM_RE = re.compile(r"(?<![A-Za-zÀ-ÖØ-öø-ÿ_])\d+(?:[.,]\d+)?%?(?:\s*(?:ms|s|min|h|KB|MB|GB|TB|Hz))?\b")
_CMP_FLAG_RE = re.compile(r"(?<!\w)--[a-z][a-z0-9-]+")
_CMP_QUOTE_RE = re.compile(r'"([^"\n]{2,})"|«([^»\n]{2,})»')
_CMP_UPPER_BOUND_RE = re.compile(
    r"(?:\b(?:no\s+máximo|em\s+até|até|abaixo\s+de|menos\s+de|inferior\s+a)\s+(?:a\s+|o\s+)?\d|[≤<]\s*\d)",
    I,
)
_CMP_LOWER_BOUND_RE = re.compile(
    r"(?:\b(?:pelo\s+menos|ao\s+menos|no\s+mínimo|acima\s+de|mais\s+de|superior\s+a|a\s+partir\s+de)\s+(?:a\s+|o\s+)?\d|[≥>]\s*\d)",
    I,
)
_CMP_EXACT_BOUND_RE = re.compile(r"\b(?:apenas|somente|exatamente)\s+\d", I)
_CMP_CERTAINTY_RE = re.compile(
    r"\b(?:pode|podem|poderia|poderiam|talvez|possivelmente|provavelmente|"
    r"aparentemente|em\s+geral|às\s+vezes|parece|parecem|tenta|tentam|"
    r"cerca\s+de|aproximadamente|provável|possível)\b",
    I,
)
_CMP_CONDITION_RE = re.compile(
    r"(?<!-)\b(?:se|caso|salvo|exceto|a\s+menos\s+que|antes\s+de|após|depois\s+de|enquanto|quando|senão|caso\s+contrário)\b",
    I,
)
_CMP_NEGATION_RE = re.compile(r"\b(?:não|nunca|jamais|nenhum|nenhuma|sem)\b", I)


def _extract_compare_tokens(text):
    urls = Counter(u.rstrip(".,;:!?") for u in URL.findall(text))
    no_urls = URL.sub(" ", text)
    code_spans = Counter(m.group(0) for m in INLINE_CODE.finditer(no_urls))
    cli_flags = Counter(_CMP_FLAG_RE.findall(no_urls))
    plain = INLINE_CODE.sub(" ", no_urls)
    quotes = Counter((m.group(1) or m.group(2)).strip() for m in _CMP_QUOTE_RE.finditer(plain))
    numbers = Counter(re.sub(r"\s+", " ", n.strip().lower()) for n in _CMP_NUM_RE.findall(plain))
    upper = Counter(m.group(0).lower() for m in _CMP_UPPER_BOUND_RE.finditer(plain))
    lower = Counter(m.group(0).lower() for m in _CMP_LOWER_BOUND_RE.finditer(plain))
    exact = Counter(m.group(0).lower() for m in _CMP_EXACT_BOUND_RE.finditer(plain))
    certainty = Counter(m.group(0).lower() for m in _CMP_CERTAINTY_RE.finditer(plain))
    conditions = Counter(m.group(0).lower() for m in _CMP_CONDITION_RE.finditer(plain))
    negations = Counter(m.group(0).lower() for m in _CMP_NEGATION_RE.finditer(plain))
    return {
        "fidelity-url": urls,
        "fidelity-code": code_spans + cli_flags,
        "fidelity-quote": quotes,
        "fidelity-number": numbers,
        "fidelity-bound": upper + lower + exact,
        "_upper": upper,
        "_lower": lower,
        "fidelity-certainty": certainty,
        "fidelity-condition": conditions,
        "fidelity-negation": negations,
    }


def compare_texts(original, rewrite, label="<compare>", check_additions=False, disabled=frozenset()):
    orig_tok = _extract_compare_tokens(original)
    new_tok = _extract_compare_tokens(rewrite)
    findings = []

    for key in ("fidelity-url", "fidelity-code", "fidelity-quote", "fidelity-number"):
        for tok, count in sorted((orig_tok[key] - new_tok[key]).items()):
            findings.append(
                _finding(
                    label,
                    0,
                    0,
                    key,
                    HARD,
                    f"Possível perda na reescrita ({count}x presente no original, ausente na reescrita).",
                    tok,
                )
            )
        if check_additions:
            for tok, count in sorted((new_tok[key] - orig_tok[key]).items()):
                findings.append(
                    _finding(
                        label,
                        0,
                        0,
                        key,
                        HARD,
                        f"Possível adição não presente no original ({count}x novo na reescrita).",
                        tok,
                    )
                )

    orig_up, new_up = sum(orig_tok["_upper"].values()), sum(new_tok["_upper"].values())
    orig_lo, new_lo = sum(orig_tok["_lower"].values()), sum(new_tok["_lower"].values())
    if (orig_up > new_up and new_lo > orig_lo) or (orig_lo > new_lo and new_up > orig_up):
        findings.append(
            _finding(
                label,
                0,
                0,
                "fidelity-direction",
                HARD,
                f"Direção de limite possivelmente invertida (superior {orig_up}->{new_up}, inferior {orig_lo}->{new_lo}).",
                ", ".join(sorted((orig_tok["_upper"] + orig_tok["_lower"]).keys())[:5]),
            )
        )

    bucket_msgs = {
        "fidelity-bound": "Contagem de limites numéricos diminuiu (ex.: 'no máximo', 'pelo menos', 'em até', '≤'). Confira se algum limite virou valor exato.",
        "fidelity-certainty": "Contagem de hedges/incerteza diminuiu (ex.: 'pode', 'talvez', 'provavelmente'). Confira se hipótese virou afirmação certa.",
        "fidelity-condition": "Contagem de condições/exceções diminuiu (ex.: 'se', 'caso', 'salvo', 'antes de'). Confira se alguma condição sumiu.",
        "fidelity-negation": "Contagem de negações diminuiu (ex.: 'não', 'nunca', 'sem'). Confira se o sentido inverteu.",
    }
    for key, msg in bucket_msgs.items():
        o_sum, n_sum = sum(orig_tok[key].values()), sum(new_tok[key].values())
        if n_sum < o_sum:
            findings.append(
                _finding(
                    label,
                    0,
                    0,
                    key,
                    HARD,
                    f"{msg} (original={o_sum}, reescrita={n_sum}).",
                    ", ".join(sorted(orig_tok[key].keys())[:5]),
                )
            )

    return [f for f in findings if f["rule"] not in disabled]


def _build_parser():
    parser = argparse.ArgumentParser(
        prog="ste-lint-pt-br.py",
        description="Linter estrutural para Português Técnico Simplificado (pt-BR), adaptado de ASD-STE100.",
    )
    parser.add_argument("files", nargs="*", help="Arquivos Markdown ou texto para verificar (padrão: stdin).")
    parser.add_argument(
        "--mode",
        choices=("strict", "flavored"),
        default="strict",
        help="strict: synonym-rotation é hard (padrão). flavored: synonym-rotation vira advisory.",
    )
    parser.add_argument(
        "--preset",
        choices=("default", "europarl"),
        default="default",
        help="default: 22/27 palavras (padrão). europarl: 20/25 palavras (razão Europarl v7 pt-en 0,999).",
    )
    parser.add_argument(
        "--kind",
        choices=("description", "instruction"),
        default="description",
        help="Tipo de texto para escolher o limite do preset (padrão: description).",
    )
    parser.add_argument(
        "--max-words",
        type=int,
        default=None,
        help="Sobrescreve o limite máximo de palavras por frase.",
    )
    parser.add_argument(
        "--baseline",
        type=int,
        default=0,
        help="Número tolerado de violações obrigatórias (hard) antes de retornar código 1 (padrão: 0).",
    )
    parser.add_argument(
        "--disable",
        default="",
        help="Lista de IDs de regras separadas por vírgula para silenciar.",
    )
    parser.add_argument(
        "--compare",
        nargs=2,
        metavar=("ORIGINAL", "REESCRITA"),
        help="Compara original e reescrita para detectar perda de números, códigos, URLs, citações, limites, inversão de direção, hedges, condições e negações.",
    )
    parser.add_argument(
        "--check-additions",
        action="store_true",
        help="Usado com --compare: também sinaliza novos números, códigos, URLs ou citações na reescrita.",
    )
    parser.add_argument("--json", action="store_true", help="Emite saída estruturada em JSON.")
    parser.add_argument("--list-rules", action="store_true", help="Lista todas as regras e sai.")
    parser.add_argument("--selftest", action="store_true", help="Executa os autotestes embutidos e sai.")
    return parser


def main(argv=None):
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.list_rules:
        for rule_id in sorted(ALL_RULE_IDS):
            level, desc = RULE_DESCRIPTIONS[rule_id]
            tag = "hard" if level == HARD else "advisory"
            print(f"{rule_id:24s} [{tag:8s}]  {desc}")
        return 0

    if args.selftest:
        selftest()
        return 0

    if args.baseline < 0:
        print("Erro: --baseline deve ser >= 0.", file=sys.stderr)
        return 2

    if args.max_words is not None and args.max_words < 1:
        print("Erro: --max-words deve ser >= 1.", file=sys.stderr)
        return 2

    disabled = frozenset(r.strip() for r in args.disable.split(",") if r.strip())
    unknown = disabled - VALID_DISABLE_IDS
    if unknown:
        print(f"Erro: regra(s) desconhecida(s): {', '.join(sorted(unknown))}", file=sys.stderr)
        return 2

    effective_max = resolve_max_words(preset=args.preset, kind=args.kind, max_words=args.max_words)
    all_findings = []
    total_words = 0

    if args.compare:
        try:
            with open(args.compare[0], "r", encoding="utf-8") as fh:
                orig_txt = fh.read()
            with open(args.compare[1], "r", encoding="utf-8") as fh:
                new_txt = fh.read()
        except OSError as exc:
            print(f"Erro ao ler arquivo para --compare: {exc}", file=sys.stderr)
            return 2
        all_findings = compare_texts(
            orig_txt,
            new_txt,
            label=f"{args.compare[0]} -> {args.compare[1]}",
            check_additions=args.check_additions,
            disabled=disabled,
        )
        total_words = count_words(new_txt)
    elif args.files:
        for path in args.files:
            try:
                with open(path, "r", encoding="utf-8") as fh:
                    content = fh.read()
            except OSError as exc:
                print(f"Erro ao ler {path}: {exc}", file=sys.stderr)
                return 2
            fnds, words = lint(
                content,
                filename=path,
                max_words=effective_max,
                preset=args.preset,
                kind=args.kind,
                mode=args.mode,
                disabled=disabled,
            )
            all_findings.extend(fnds)
            total_words += words
    else:
        content = sys.stdin.read()
        fnds, words = lint(
            content,
            filename="<stdin>",
            max_words=effective_max,
            preset=args.preset,
            kind=args.kind,
            mode=args.mode,
            disabled=disabled,
        )
        all_findings.extend(fnds)
        total_words += words

    hard_count = sum(1 for f in all_findings if f["level"] == HARD)
    advisory_count = len(all_findings) - hard_count
    per_100 = round((len(all_findings) / total_words) * 100, 2) if total_words else 0.0

    if args.json:
        payload = {
            "mode": args.mode,
            "preset": args.preset,
            "kind": args.kind,
            "max_words": effective_max,
            "words": total_words,
            "count": len(all_findings),
            "hard_count": hard_count,
            "advisory_count": advisory_count,
            "baseline": args.baseline,
            "per_100_words": per_100,
            "violations": all_findings,
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        for f in all_findings:
            tag = "HARD" if f["level"] == HARD else "ADVISORY"
            print(f"{f['file']}:{f['line']}:{f['col']}: [{tag}] {f['rule']}: {f['message']} ({f['match']!r})")
        if all_findings:
            print(
                f"\nResumo: {hard_count} hard, {advisory_count} advisory "
                f"({total_words} palavras, {per_100}/100 palavras, limite={effective_max}, baseline={args.baseline})."
            )

    return 1 if hard_count > args.baseline else 0


if __name__ == "__main__":
    sys.exit(main())
