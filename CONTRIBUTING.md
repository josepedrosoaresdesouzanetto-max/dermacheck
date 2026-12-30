# Trabalho em equipe

Antes de enviar uma branch, siga a [política de segurança](SECURITY.md). Na raiz do projeto, execute
`python -I -X utf8 scripts/verificar_publicacao.py --paths` e, depois de selecionar os arquivos com Git,
`python -I -X utf8 scripts/verificar_publicacao.py --staged --paths`.
O primeiro comando examina a cópia de trabalho. O segundo verifica o conteúdo preparado para o commit.
Se houver um bloqueio, resolva a causa antes de publicar. Uma pessoa diferente do autor deve revisar a entrega.

## Responsáveis e branches propostas

| Integrante | Cartões atuais | Branch sugerida |
|---|---|---|
| Raíla | B01–B07 | `equipe/raila-b01-b07` |
| Bruno | B08–B11 | `equipe/bruno-b08-b11` |
| Vinicius | B12–B14 | `equipe/vinicius-b12-b14` |
| Pedro Netto | B15–B17 | `equipe/pedro-b15-b17` |
| Fellipe | B18–B21 | `equipe/fellipe-b18-b21` |
| Gilmar | B22–B26 | `equipe/gilmar-b22-b26` |
| Julio | B27–B31 | `equipe/julio-b27-b31` |

Enquanto o PR nº 2 estiver aberto, a entrega multibase está em `feature/integracao-seis-bases`. Para trabalho que dependa dela, parta de `origin/feature/integracao-seis-bases` após `git fetch origin` e indique essa branch como base do PR. Após sua integração, use a main atualizada. Cada responsável abre uma branch quando iniciar seu trabalho e identifica no PR cartão, fonte, unidade de análise, validações e decisões pendentes.

Para o repasse, compartilhe os links dos guias de [Bruno](docs/repasse/bruno.md), [Vinicius](docs/repasse/vinicius.md) e [Pedro](docs/repasse/pedro.md) com os integrantes que têm acesso ao repositório privado. Os links relativos abrem os agregados no mesmo commit. Produtos individuais, imagens, pacote do professor e evidências com IDs ficam no ambiente autorizado. Para uso local da entrega 1.1, siga o [guia de reprodução](docs/guia_reproducao_multibase.md).

## Fluxo de colaboração

A equipe trabalha sobre `main`. Cada integrante cria uma branch por alteração. O Módulo 1 mantém os contratos, scripts e testes de dados. Os demais integrantes organizam seu código em diretórios próprios e descrevem no PR quais produtos consumiram. O guia de reprodução contém os comandos de instalação e testes.

```powershell
git switch main
git pull --ff-only
git switch -c feature/eda-distribuicoes
# Faça a alteração do seu módulo e execute os testes pertinentes.
git status --short
git add --patch
git commit -m "Descreve as distribuições por imagem e lesão"
git push -u origin HEAD
gh pr create --base main --fill
```

Antes de abrir o PR, confira a lista de arquivos e descreva a mudança de granularidade, esquema ou população, se houver. Mudanças no contrato exigem atualizar exemplos, testes e os módulos consumidores atingidos na mesma entrega. Em um conflito, preserve o trabalho do outro integrante e converse com o responsável pelo arquivo. Não force push em branches compartilhadas. O acesso da equipe depende de concessão pelo titular do repositório.

Cada integrante reconstrói localmente os arquivos por imagem. Antes de compartilhar resultados, confira licença, atribuição, granularidade e ausência de dados individuais nas tabelas publicadas. O fluxo de GitHub Actions usa fixtures sintéticas para verificar a implementação sem transferir a HAM10000.
