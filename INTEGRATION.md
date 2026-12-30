# Integração global opcional em sessões de agente

O skill deste repositório funciona por gatilho: o agente ativa o skill quando você pede para simplificar ou reescrever um texto em português brasileiro. Para aplicar o núcleo do estilo **por padrão em todas as sessões**, adicione o bloco abaixo ao seu arquivo de instruções do usuário:

- **Claude Code:** `$HOME/.claude/CLAUDE.md`
- **Codex / ZCode / agentes compatíveis:** `$HOME/.agents/AGENTS.md`
- **GitHub Copilot (por repositório):** `.github/copilot-instructions.md`

Essa configuração é opcional e não é necessária para usar o skill. Substitua `<caminho-do-skill>` pelo diretório onde você instalou o repositório e reinicie a sessão.

---

````markdown
## Estilo técnico em português brasileiro (skill asd-ste100-pt-br)

Aplique estas regras ao redigir ou revisar **texto técnico em português brasileiro**: documentação, arquivos README, comentários de código, mensagens de erro, descrições de ferramentas, prompts e instruções entre agentes. Não aplique a texto literário ou publicitário e não corte fatos importantes para reduzir o tamanho.

Núcleo das regras:

- Preserve a modalidade: nunca transforme `pode`, `poderia`, `talvez`, `possivelmente` ou `provavelmente` em afirmação certa. Mantenha um hedge por afirmação incerta.
- Use o verbo direto em vez de nominalização: `verifique`, não `realize a verificação`; `instale`, não `proceda à instalação`.
- Escreva uma instrução por frase, em voz ativa, nomeando quem executa a ação.
- Escolha **imperativo (`você`)** ou **infinitivo impessoal** para instruções e mantenha a mesma forma no documento inteiro. Nunca misture `você`, `tu` e `o senhor`.
- Mantenha frases curtas: até 22 palavras em instruções e até 27 palavras em descrições (ou 20 / 25 palavras quando o usuário pedir o preset Europarl v7).
- Não use ponto e vírgula, gerundismo (`vai estar enviando`), burocratês (`no âmbito de`, `a fim de`, `mediante`) nem adjetivos de marketing sem métrica (`robusto`, `inovador`, `intuitivo`).
- Mantenha substantivos técnicos consagrados no Brasil (`commit`, `deploy`, `branch`, `log`, `API`) com consistência, mas evite verbos em "portuglês" (`deployar`, `commitar`, `buildar`, `setar`).
- Use o mesmo termo para o mesmo conceito em todo o texto. Não altere nomes exatos de APIs, comandos, variáveis, status ou citações.
- Se simplificar perder precisão ou condição de segurança, mantenha a frase original e informe o motivo.

Para documentos longos em pt-BR (relatórios, guias, README), rode o linter em modo `flavored` antes de finalizar:

`python3 "<caminho-do-skill>/scripts/ste-lint-pt-br.py" --mode flavored <arquivo>`

Quando o usuário pedir explicitamente para reescrever ou simplificar texto técnico em pt-BR, invoque o skill `asd-ste100-pt-br` completo (que segue o formato de saída enxuto e gera a tabela de regras sob pedido).
````
