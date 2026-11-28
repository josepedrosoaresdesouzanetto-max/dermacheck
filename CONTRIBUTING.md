# Trabalho em equipe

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
