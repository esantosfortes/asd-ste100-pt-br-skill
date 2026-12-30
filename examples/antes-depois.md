# Exemplos Antes e Depois (pt-BR)

Este arquivo ilustra as regras do Português Técnico Simplificado em casos reais de agentes de IA e documentação técnica. Todos os blocos **Antes** ficam entre marcadores `ste-lint: off/on` porque contêm violações propositais. Todos os blocos **Depois** ficam **fora** desses marcadores e passam limpos no linter.

## 1. Ilustrações por regra

### Nominalização e burocratês

<!-- ste-lint: off -->

**Antes:**
> No âmbito da manutenção diária, realize a verificação dos arquivos de log a fim de efetuar a exclusão dos registros expirados.

<!-- ste-lint: on -->

**Depois:**
> Na manutenção diária, verifique os arquivos de log. Exclua os registros expirados.

### Gerundismo e voz passiva sintética

<!-- ste-lint: off -->

**Antes:**
> O robô vai estar monitorando a fila e, quando o limite for atingido, envia-se um alerta para o canal.

<!-- ste-lint: on -->

**Depois:**
> O robô monitora a fila. Quando a fila atinge o limite, o robô envia um alerta para o canal.

### Cadeia de `que`, cadeia de `de/do/da` e pronome `o mesmo`

<!-- ste-lint: off -->

**Antes:**
> A validação da configuração do serviço de fila de tarefas do agente falhou no cenário onde o arquivo que o usuário enviou continha um campo que o servidor não aceitou, então exclua o mesmo.

<!-- ste-lint: on -->

**Depois:**
> A configuração da fila de tarefas falhou. O arquivo enviado pelo usuário contém um campo rejeitado pelo servidor. Exclua esse arquivo.

### Gírias em "portuglês" (mantendo substantivos técnicos consagrados)

<!-- ste-lint: off -->

**Antes:**
> Antes de deployar a aplicação, você precisa buildar o projeto, commitar as mudanças na branch e setar o token no ambiente.

<!-- ste-lint: on -->

**Depois:**
> Antes de fazer o deploy da aplicação, compile o projeto. Registre o commit na branch. Defina o token no ambiente.

### Modal `deveria`

<!-- ste-lint: off -->

**Antes:**
> O cliente deveria enviar o cabeçalho de autenticação. O servidor deveria responder em até 2 segundos.

<!-- ste-lint: on -->

**Depois:**
> O cliente deve enviar o cabeçalho de autenticação. O servidor provavelmente responde em até 2 segundos.

## 2. Quatro exemplos completos para saída de agentes

### Caso A — Descrição de ferramenta (Modo Rigoroso)

<!-- ste-lint: off -->

**Antes:**
> Esta ferramenta poderosa e robusta vai estar tentando realizar a sincronização do estado entre os diversos backends que foram configurados; caso um conflito seja detectado, ela pode resolvê-lo de forma fluida mediante a estratégia que foi definida, ou então o conflito será exibido para revisão manual.

<!-- ste-lint: on -->

**Depois:**
> Esta ferramenta tenta sincronizar o estado entre os backends configurados. Se encontra um conflito, a ferramenta lê a estratégia definida. Se a estratégia permite resolução automática, a ferramenta pode resolver o conflito sem ação humana. Se a ferramenta não resolve o conflito, ela exibe o conflito para revisão manual.

*Regras corrigidas:* adjetivos de marketing (`poderosa`, `robusta`, `de forma fluida`), gerundismo (`vai estar tentando`), nominalização (`realizar a sincronização`), ponto e vírgula, burocratês (`mediante`), voz passiva e frase longa.
*Hedges preservados:* `tenta` e `pode resolver`.

### Caso B — Mensagem de erro com múltiplos hedges (Modo Rigoroso)

<!-- ste-lint: off -->

**Antes:**
> Possivelmente ocorreu um erro durante o processamento da sua solicitação devido a uma provável incompatibilidade no formato de dados esperado, a qual pode ter sido causada por uma versão desatualizada do cliente.

<!-- ste-lint: on -->

**Depois:**
> Sua solicitação pode ter falhado. A causa provável é um formato de dados diferente do esperado pelo servidor. Uma versão antiga do cliente pode causar essa diferença. Verifique a versão do cliente.

*Regras corrigidas:* frase longa com subordinada encadeada (`a qual`) e voz passiva (`pode ter sido causada`).
*Hedges preservados:* um hedge para cada afirmação incerta (`pode ter falhado`, `provável`, `pode causar`).

### Caso C — Instrução entre agentes em imperativo (Modo Rigoroso)

<!-- ste-lint: off -->

**Antes:**
> Ao receber o payload, proceda à validação do esquema JSON e, se houver erros críticos, pare todas as ações e notifique o orquestrador imediatamente, caso contrário dê início ao processamento e depois confira o resultado no log, deletando os arquivos temporários após o término.

<!-- ste-lint: on -->

**Depois:**
> Ao receber o payload, valide o esquema JSON. Se houver erros críticos, interrompa todas as ações e notifique o orquestrador imediatamente. Se não houver erros críticos, inicie o processamento. Depois, verifique o resultado no log. Por fim, exclua os arquivos temporários.

*Regras corrigidas:* nominalizações (`proceda à validação`, `dê início ao processamento`), frase longa com múltiplas instruções, rotação de sinônimos e gerúndio no fim (`deletando`).

### Caso D — Trecho de README / Changelog (Modo Estilo STE)

<!-- ste-lint: off -->

**Antes:**
> Na versão 2.0, realizamos uma reformulação inovadora no motor de cache, por meio da qual a busca de dados ficou ultraveloz e sem esforço, reduzindo o uso de memória; além disso, foram adicionados novos filtros de consulta, etc.

<!-- ste-lint: on -->

**Depois:**
> Na versão 2.0, reescrevemos o motor de cache. A consulta de dados agora responde 45% mais rápido e consome 30% menos memória. Adicionamos filtros de consulta por data, status e identificador.

*Regras corrigidas:* nominalização (`realizamos uma reformulação`), adjetivos de marketing sem métrica (`inovadora`, `ultraveloz`, `sem esforço`), burocratês (`por meio da qual`), ponto e vírgula, voz passiva e abreviação vaga (`etc.`).

## 3. Exemplo de checklist em infinitivo impessoal (forma alternativa consistente)

Este skill permite usar **imperativo (`você`)** ou **infinitivo impessoal**, desde que o documento inteiro mantenha uma única forma.

1. Abrir o arquivo de configuração.
2. Verificar o endereço do servidor.
3. Salvar as alterações.
4. Reiniciar o serviço.

## 4. Comparação entre presets de comprimento (`default` vs `europarl`)

A frase abaixo tem **21 palavras**. Ela passa no preset **Padrão pt-BR** para instruções (limite 22), mas ultrapassa o preset **Europarl v7** para instruções (limite 20):

<!-- ste-lint: off -->

> Verifique o status da conexão com o banco de dados principal antes de iniciar a migração das tabelas de auditoria hoje.

<!-- ste-lint: on -->

**Versão compatível com o preset Europarl v7 (≤20 palavras por instrução):**
> Verifique o status da conexão com o banco principal. Depois, inicie a migração das tabelas de auditoria.
