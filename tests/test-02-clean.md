# Guia operacional do agente de sincronização (test-02-clean)

Este documento descreve o fluxo de sincronização e trata erros com clareza. Todas as frases respeitam o limite estrito e preservam hedges legítimos.

## Fluxo principal

A ferramenta tenta sincronizar o estado entre os servidores configurados. Se encontra um conflito, a ferramenta lê a estratégia definida no arquivo.

Se a estratégia permite resolução automática, a ferramenta pode resolver o conflito sem ação humana. Se a ferramenta não resolve o conflito, ela exibe o alerta no log.

## Diagnóstico de falhas

Sua solicitação pode ter falhado. A causa provável é um formato de dados diferente do esperado pela API.

Talvez o token de acesso tenha expirado. Possivelmente o cache local parece desatualizado. Em geral, o servidor pode estar processando a fila agora.

## Passos de verificação

1. Abra o arquivo de configuração no diretório do projeto.
2. Verifique o endereço do servidor e o valor do token.
3. Faça o commit da alteração na branch de teste.
4. Execute o deploy no ambiente de homologação.

## Tabela de códigos

| Código | Significado | Ação |
|---|---|---|
| `200` | Resposta válida | Continue o fluxo |
| `401` | Token expirado | Gere um novo token |
| `503` | Serviço indisponível | Tente novamente em 30 segundos |

Consulte a documentação completa em https://github.com/esantosfortes/asd-ste100-pt-br-skill antes de alterar o serviço.

```python
# Código dentro de bloco cercado nunca dispara o linter:
# Realize a verificação; o robô vai estar enviando.
def check_status(code: int) -> bool:
    return code == 200
```
