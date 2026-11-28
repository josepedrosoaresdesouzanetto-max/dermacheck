# Aceite da entrega do Módulo 1

**Aceite complementar do contrato 1.1.** Executadas as verificações dos três originais, das 22 saídas, das chaves e rótulos, das divergências anatômicas, da rastreabilidade das duas referências externas e dos 50 testes. A reprodução e a integridade foram confirmadas em dois ambientes. Há revisão humana pendente para os 479 candidatos visuais e incerteza sobre dois pares da literatura. O aceite técnico não atribui significado clínico aos sinais. [Matriz de achados e decisões](auditoria_complementar_final.md)

A matriz registra verificações técnicas realizadas sobre a HAM10000 v4.0. A revisão crítica empregou uma segunda implementação de contagem e de hash pelo mesmo agente. A homologação acadêmica por uma pessoa é posterior.

| Requisito | Estado | Evidência verificável |
|---|---|---|
| Repositório local | Concluído | Histórico inicia em 7d6223d, branch feature/data-engineering |
| Remoto autorizado | Concluído | Repositório privado identificado por GitHub CLI, URL no README de colaboração e no relatório individual |
| Fonte dos dados | Concluído | docs/fontes_e_licencas.md e campo url do manifesto |
| Licença dos dados | Concluído | Campo termsOfUse do catálogo v4 e atribuição do depósito |
| Arquivos disponíveis e inventariados | Concluído | data/manifests/dataset_manifest.json e inventário por membro JPEG |
| Hashes calculados | Concluído | MD5 da fonte, SHA-256 por original, por membro e por saída |
| Originais preservados | Concluído | Releitura em validate e cotejo do segundo download |
| Auditoria executada | Concluído | reports/validations/audit.json |
| Ausências analisadas | Concluído | Completude por campo, classe e quantidade de campos na linha |
| Duplicações investigadas | Concluído | Contagens por ID, lesão, bytes e similaridade, evidências por par no diretório privado |
| Integridade dos arquivos | Concluído | Verificação dos ZIPs, decodificação e correspondência de todos os membros |
| Pipeline de limpeza | Concluído | src/dermacheck/metadata.py e entrada prepare |
| Transformações documentadas | Concluído | reports/tables/transformations.csv |
| Dicionário produzido | Concluído | docs/dicionario_dados.md |
| Exportações | Concluído | Três produtos descritos no recibo local e reconciliados na releitura |
| Contrato criado | Concluído | docs/contrato_dados.md e regras de agrupamento executáveis |
| Testes implementados | Concluído | tests/unit e tests/integration |
| Testes executados | Concluído | reports/validations/testes.json |
| Falhas documentadas | Concluído | Relatório técnico, seção 13 |
| Relatório técnico | Concluído | docs/relatorio_tecnico_engenharia.md |
| Relatório individual | Concluído | docs/relatorio_contribuicao_individual.md |
| Roteiro de apresentação | Concluído | docs/roteiro_apresentacao.md |
| README | Concluído | README.md orienta os seis módulos |
| Gitignore | Concluído | git check-ignore executado para originais, produtos, detalhes privados e .env |
| Segredos e conteúdo individual | Concluído no escopo da inspeção | Verificação de caminhos, extensões e padrões de credencial nos arquivos preparados para publicação. Limites da varredura abaixo. |
| Commits realizados | Concluído | git log --oneline --all |
| Arquitetura entre módulos | Concluído | docs/arquitetura.md, CONTRIBUTING.md e contrato |
| Reprodução em clone limpo | Concluído | Segundo download, instalação isolada, geração e comparação dos hashes de todos os produtos constantes do recibo |
| Revisão humana e licença de código | Parcial | Responsabilidade e escopo registrados. Homologação por Pedro/equipe e decisão institucional sobre licenciamento permanecem abertas. |

## Revisão crítica e limites

A revisão cotejou uma contagem SQL do CSV com o relatório de classes e recontou as ausências sem reutilizar a limpeza de Pandas. Reabriu cada membro dos ZIPs e confrontou o SHA-256 com o inventário por imagem. O teste independente preservou a associação entre todos os IDs e os respectivos rótulos. O agrupamento considera proximidade de cor no segundo estágio para reduzir colisões do dHash. O validador confere o conjunto exato de arquivos esperados no recibo antes de aceitar os hashes. A execução repetida em clone limpo cobre a CLI normal, com downloads próprios e uma instalação nova das dependências.

A conferência de publicação abrange os arquivos rastreados, as regras de exclusão e padrões conhecidos de segredo. A inspeção da privacidade dos JPEGs abrange campos de contêiner e a leitura do inventário. Nem a ausência de um padrão de segredo nem a ausência de EXIF equivale a inspeção humana de todos os pixels. O risco de coincidências entre imagens transformadas fica registrado no contrato do Módulo 3. A ausência de paciente e fototipo limita inferências por pessoa e avaliações de equidade.

[Recontagem independente](../reports/validations/revisao_independente.json) · [Reprodução](../reports/validations/reproducao.json) · [Testes](../reports/validations/testes.json)
