# Segurança e publicação de dados do DermaCheck

O repositório privado recebe código, documentação e resultados agregados. Mantenha o pacote do professor, imagens originais, tabelas por pessoa, lesão ou imagem, previsões individuais e chaves de ligação no ambiente autorizado. Um identificador técnico pode permitir cruzar registros de fontes diferentes. Acesso ao GitHub não substitui autorização de redistribuição.

## Antes do primeiro envio

1. Crie uma branch. Trabalhe com dados reais fora da pasta versionada. Confirme as condições de uso e a atribuição de cada fonte.
2. Revise o conteúdo efetivo. Em notebooks, inspecione também as saídas, os anexos e metadados após a execução. Em arquivos Office, verifique abas e linhas ocultas, caches, conexões, comentários e objetos incorporados. Examine imagens, PDFs, relatórios, logs e grupos tão pequenos que possam revelar indivíduos.
3. Na raiz do projeto, execute os comandos abaixo com Python 3.13. O primeiro examina arquivos rastreados e novos não ignorados. O segundo confere o índice do Git, inclusive arquivos adicionados à força. Use `--paths` apenas em terminal privado.

```powershell
python -I -X utf8 scripts/verificar_publicacao.py --paths
git status --short
# Depois de selecionar apenas os arquivos destinados ao commit
python -I -X utf8 scripts/verificar_publicacao.py --staged --paths
git diff --cached --stat
```

4. Resolva qualquer bloqueio antes do commit. Examine todos os commits locais antes do push. Corrigir só a versão mais recente não impede o envio de uma anterior. Se houver dúvida, suspenda o envio e peça revisão privada.
5. Abra um pull request e solicite revisão de outro integrante. Aguarde os testes, confira a comparação com a branch de destino e registre a decisão no GitHub. Não descreva um resultado automatizado como autorização humana.

### Verificação local opcional

O arquivo [pre-commit](.githooks/pre-commit) recusa commits diretos na `main` e executa a verificação do índice. A adesão é individual. Antes de ativar, leia o arquivo, confira se `python` chama a versão correta e verifique se já existem hooks ou uma configuração com `git config --show-origin --get core.hooksPath`. Se existirem, preserve-os e combine a integração com o administrador. Em sistemas Unix, o arquivo precisa ser executável.

Em uma cópia exclusiva do projeto, sem hooks anteriores e após concordar com o código do hook, a ativação local é feita com `git config --local core.hooksPath .githooks`. A configuração local pode afetar todos os worktrees do mesmo clone. Revise mudanças na pasta antes de executar Git em outra branch. Quando não havia configuração local anterior, `git config --local --unset core.hooksPath` desfaz a ativação. O hook não é obrigatório no servidor.

## O que o verificador cobre

- Recusa pastas de dados, nomes de originais, arquivos sem política definida, links simbólicos e arquivos acima de 8 MiB. Procura padrões de credenciais, identificadores e combinações de campos clínicos.
- Para notebooks, gráficos, HTML, PDFs e documentos Office, compara o SHA-256 de cada arquivo com o [manifesto de revisão](.github/arquivos-revisao.json). Os hashes iniciais registram a versão de referência. Não representam uma autorização ou laudo de anonimização.
- Inspeciona saídas de notebooks e a estrutura interna do XLSX. A política local limita o pacote a 512 partes e 16 MiB descompactados, com até 500 linhas por aba ou registros por cache. Esses limites são preventivos e não definem anonimato. Conteúdo oculto, conexões externas ou anexos não previstos exigem uma exportação agregada limpa.
- Para substituir um arquivo do manifesto, o autor deve inspecionar o conteúdo, calcular o SHA-256 dos bytes destinados ao Git, atualizar apenas a entrada necessária e justificar a mudança na PR. Um segundo integrante confere o arquivo e o hash. No PowerShell, use `(Get-FileHash -Algorithm SHA256 -LiteralPath 'caminho-do-arquivo').Hash.ToLowerInvariant()`. Em arquivos de texto, confira também as terminações de linha.
- O fluxo de qualidade verifica a versão recebida antes de instalar as dependências do projeto. Não impede a transferência inicial ao GitHub. A varredura não cobre todo o histórico, não faz OCR e não reconhece todos os formatos de credencial, dados indiretos ou combinações raras. Não use logs de CI para circular material bloqueado.

## Responsabilidades propostas

| Papel | Ação |
|---|---|
| Autor de cada entrega | Verificar fontes, licenças, código e conteúdo salvo antes de enviar. |
| Guardião dos dados e segundo revisor | Conferir campos, granularidade, riscos de identificação e alterações no manifesto. |
| Engenharia e responsáveis pelas análises | Conferir os testes e o [contrato de partições](docs/contrato_multibase.md). Usar apenas partições autorizadas e manter cada grupo em uma única divisão. |
| Administração do repositório | Manter o repositório privado, revisar acessos, avaliar forks e coordenar incidentes com a equipe e o responsável acadêmico. |

O [CODEOWNERS](.github/CODEOWNERS) propõe revisores. O administrador deve confirmar com a equipe a divisão, as permissões e a disponibilidade de regras no plano contratado. Quando disponíveis, exigir PR com revisão independente, sucesso do teste `contract`, proteção contra exclusão e force push, varredura de segredos e proteção de push. Preservar a visibilidade privada mesmo que algum recurso esteja indisponível.

## Se encontrar uma exposição

1. Interrompa novos envios e avise o administrador e o responsável acadêmico por canal privado. Informe apenas caminho, commit, horário e categoria do problema. Não cole dados reais, segredos ou capturas de registros em issues ou no grupo.
2. Se houver uma credencial real, peça sua revogação ou rotação imediata ao titular. Avaliem quem tinha acesso, as licenças, clones, branches, forks, PRs, logs, caches e artefatos. Preservem as evidências em local restrito.
3. Removam a exposição da versão corrente e revisem o restante do histórico. Qualquer ação de reescrita ou mudança de permissões deve ser autorizada e coordenada, com recuperação planejada. Sigam as orientações da instituição para eventuais comunicações.
4. Repitam as verificações e registrem o que ficou pendente, sem divulgar conteúdo individual.

Referências do GitHub para [revisores](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners), [proteção da branch](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) e [dados no histórico](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository).
