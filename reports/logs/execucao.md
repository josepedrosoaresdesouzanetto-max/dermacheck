# Registro da execução • 28/11/2026

| Operação verificada | Evidência e resultado |
|---|---|
| Consulta prévia ao GitHub | Listagem autenticada e consulta nominal com HTTP 404 antes da criação. Depois, a API confirmou o repositório privado com branch padrão main. |
| Transferência inicial | curl com HTTPS e arquivos parciais. Conferidos tamanhos, MD5 publicados e SHA-256 calculados dos três originais de treinamento. |
| Aquisição documental | Catálogo v4.0 e XML do artigo com DOI confirmado. Manifesto local data/manifests/references.json. |
| Preparação e aceite | CLI prepare/all e validate. Releitura das três interfaces conciliou todas as 10.015 imagens. |
| Diagnóstico de regressões | Na primeira rodada integrada, dois testes falharam entre 34. Foram investigados tipos do índice e versão da saída lida. Na rodada aceita, todos passaram. |
| Execução isolada | Clone local sem dados, novo ambiente virtual Python 3.13, instalação via constraints, segundo download de cada original, reconstrução e suíte completa. |
| Conferência independente | Segunda implementação com SQLite, csv e zipfile. Confrontados contagens, rótulos, nulos, hashes de membros e pares exatos. |
| Portabilidade | Fixados terminadores LF na escrita de JSON para que a auditoria versionada mantenha os bytes sob checkout em outra plataforma. |
| Verificação de material publicado | Conferidos caminhos rastreados por Git, ausência de diretórios privados, extensões sensíveis, links internos de Markdown e padrões conhecidos de credencial. Células do notebook executadas contra dados reais. |
| CI no GitHub | O primeiro push com o fluxo completo executou Ruff e 29 testes portáveis em Ubuntu nas duas branches. Cinco testes que exigem a HAM10000 ficaram para a execução local. |

[Logs de CI em main](https://github.com/josepedrosoaresdesouzanetto-max/dermacheck/actions/runs/46188565189) · [Logs de CI na branch de desenvolvimento](https://github.com/josepedrosoaresdesouzanetto-max/dermacheck/actions/runs/46188565831) · [Evidência de cada teste local](../validations/testes.json) · [Cotejo de hashes](../validations/reproducao.json)

Os comandos para repetir cada etapa estão no [guia de reprodução](../../docs/guia_reproducao.md). O resultado de cada execução futura da CI ficará associado ao commit correspondente na aba Actions.
