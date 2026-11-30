# Relatório individual de contribuição técnica

## Pedro Netto · Engenharia e Qualidade de Dados

| Etapa | Contribuição no projeto | Evidência |
|---|---|---|
| 1 · HAM10000 | Aquisição verificável, reconciliação de 10.015 imagens e seus metadados, preparação CSV/Parquet e controle de qualidade | [Engenharia original](relatorio_tecnico_engenharia.md) |
| 2 · Auditoria complementar | Investigação de duplicação, divergências de atributos, qualidade visual e proteção de grupos relacionados. A suíte da engenharia passou a 50 testes. | [Auditoria HAM](auditoria_complementar_final.md) |
| 3 · Integração multibase | Inventário do pacote, comparação por fonte, separação de grãos, conflitos, contratos novos, produtos analíticos e recontagem por SQL. Os seis novos testes elevam o total desta branch para 56. | [Relatório multibase](relatorio_engenharia_multibase.md) |

Pedro localizou e disponibilizou o pacote do professor, definiu o escopo do Módulo 1 e solicitou preservação da HAM e do ML. A sessão registra a execução técnica automatizada pelo Codex, incluindo implementação, regras conservadoras de consolidação, testes e abertura da proposta de revisão. A equipe poderá usar as tabelas de fatores e de biópsia para suas análises. Permanecem com Pedro e os responsáveis pelos cartões a revisão das convenções, a interpretação de associação, os gráficos e a defesa acadêmica. O PR registra uma proposta técnica, sujeita ao aceite humano.

**Contribuição complementar.** Pedro solicitou a reabertura da auditoria e definiu critérios de investigação e preservação. Codex executou a recontagem, a verificação visual dirigida, o cotejo com a revisão científica e as correções de software. A fase complementar ampliou a suíte de 34 para 50 testes e identificou 20 pares entre IDs de lesão distintos que merecem proteção no particionamento. A equipe deve validar as interpretações em sua apresentação. As seções abaixo documentam a entrega inicial. [Relatório complementar](auditoria_complementar_final.md)

**Pedro Netto**  
Responsável pelo Módulo 1: Engenharia e Qualidade de Dados  
Projeto Integrador DermaCheck · Trilha de Análise de Dados · FAP 2026

## A. Responsabilidade assumida

Pedro especificou a responsabilidade de fornecer à equipe uma base rastreável para análise de lesões dermatológicas. Essa responsabilidade inclui definir a unidade observada, tornar visíveis ausências e inconsistências e entregar critérios pelos quais outro integrante possa aceitar ou contestar uma exportação. O resultado interessa a todos os módulos porque uma chave mal interpretada afeta desde uma contagem de BI até uma avaliação de modelo.

## B. Problema de engenharia

A HAM10000 circula em diferentes distribuições. O depósito original, a tarefa ISIC e o espelho do Kaggle têm formas de empacotamento e declarações de licença próprias. O depósito ainda contém arquivos para tarefas de teste e segmentação. Era necessário identificar a publicação correta, delimitar a população usada e conservar a relação entre cada linha de metadados e uma imagem efetivamente legível. Repetições da lesão e desconhecimento de variáveis exigiam tratamentos distintos.

## C. Atividades executadas sob responsabilidade do módulo

| Atividade | Implementação e evidência |
|---|---|
| Interpretar o desafio | Texto das 19 páginas do material Horizon consultado. Resumo e identificação por hash em [diagnóstico](diagnostico_inicial.md). |
| Selecionar e adquirir | Consulta ao catálogo v4.0, transferência dos três arquivos e verificação por MD5 publicado e SHA-256 local. [Fontes](fontes_e_licencas.md). |
| Investigar qualidade | Recontagem por imagem e lesão, estrutura do CSV, domínio, ausências, qualidade de arquivo, similaridade e conflitos internos. [Auditoria](relatorio_qualidade.md). |
| Tratar e padronizar | Conversão de idades, sentinelas explícitos, ordenação e preservação das chaves. [Log por regra](../reports/tables/transformations.csv). |
| Implementar e testar | Pacote Python instalável, CLI, contratos, testes negativos e positivos, validações da base real e CI com fixtures. [Suíte](../tests). |
| Entregar | Três produtos locais, dicionário, contrato, inventários, documentação para colaboração e repositório privado. [Contrato](contrato_dados.md). |

## D. Método e decisões

O pedido de Pedro priorizou a fonte acadêmica, a preservação das imagens originais, a prevenção de vazamento e a publicação privada do código. O Codex implementou essas escolhas em uma única CLI e acrescentou um recibo de hashes para distinguir uma geração aceita de uma interrompida. O processamento abre cada JPEG no ZIP e conserva `image_id` em todas as interfaces. A combinação permite reconstruir a origem de uma linha sem manter uma segunda cópia descompactada do acervo.

## E. Problemas encontrados e ação tomada

Os arquivos contêm dois pares idênticos com IDs de imagem diferentes. A exclusão automática mudaria as contagens oficiais. O módulo conservou as linhas e mediu o efeito da repetição por lesão. Em outros dois grupos há diferenças de granularidade anatômica, e nove lesões aparecem em duas subcoleções. As evidências privadas permitem que a equipe investigue casos específicos sem publicar registros individuais.

A comparação perceptual simples produziu 2.051 candidatos. A segunda comparação de cor reduziu esse conjunto a 15 pares muito próximos, todos na mesma lesão, incluindo os dois exatos. Isso evidencia por que uma distância perceptual isolada seria insuficiente para alterar um rótulo. A primeira rodada de testes integrados também expôs uma diferença de tipo na comparação independente e a leitura de uma entrega anterior. As causas e correções estão documentadas no [relatório técnico](relatorio_tecnico_engenharia.md).

## F. Resultados obtidos

| Indicador verificado | Resultado |
|---|---:|
| Linhas adquiridas / aprovadas no contrato / exportadas por interface | 10.015 / 10.015 / 10.015 |
| JPEGs decodificados / ausentes / órfãos | 10.015 / 0 / 0 |
| Lesões distintas / lesões com várias imagens | 7.470 / 1.956 |
| IDs de imagem repetidos / pares idênticos por SHA-256 | 0 / 2 |
| Idade / sexo / localização ausentes | 57 / 57 / 234 |
| Imagens com todos os campos / com três ausências | 9.761 / 47 |
| Idades preenchidas convertidas para inteiro | 9.958 |
| Testes locais aprovados / falhas finais | 34 / 0 |

A validade aqui corresponde às regras declaradas de esquema, domínio e reconciliação. O contraste entre dois pares binários idênticos e 1.956 lesões repetidas explica por que uma exclusão por `lesion_id` perderia vistas legítimas. [Métricas estruturadas](../reports/validations/audit.json) · [Resultados dos testes](../reports/validations/testes.json)

## G. Contribuição para a equipe

- **EDA** pode filtrar ou estratificar a completude e escolher o denominador apropriado sem reprocessar as imagens.
- **Machine Learning** recebe a lista explícita de atributos candidatos, o alvo e um verificador que rejeita sobreposição da mesma lesão entre partições.
- **Explicabilidade** pode relacionar erros futuros a classes, subcoleções e método de referência por chave de imagem, respeitando os limites demográficos da fonte.
- **BI** recebe uma tabela plana com chaves para calcular imagens e lesões únicas em cada filtro.
- **Documentação e apresentação** podem citar inventários, testes e contagens auditadas e distinguir reprodução de validação clínica.

## H. Competências evidenciadas na entrega

O código demonstra leitura tipada com Pandas, análise de integridade com hashes, processamento de arquivos compactados, Parquet com PyArrow e interfaces consumíveis em CSV. A conferência em SQLite oferece uma contagem independente da implementação principal. Git, GitHub Actions e pytest apoiam colaboração, regressão e reprodutibilidade. A contribuição humana deve ser avaliada também pela capacidade de Pedro explicar essas escolhas e revisar suas consequências.

## I. Limitações e revisão pendente

Não há chave de paciente, fototipo ou série temporal confiável. O pipeline não avalia qualidade clínica da imagem e o teste de semelhança tem sensibilidade limitada. A confirmação dos significados das divergências anatômicas e o uso de agregações por lesão exigem decisão humana conforme a pergunta da equipe. A definição da licença do código cabe aos autores e à instituição.

## J. Evidências de execução

Repositório privado [DermaCheck](https://github.com/josepedrosoaresdesouzanetto-max/dermacheck). O commit `7d6223d` registra o diagnóstico e a estrutura inicial. O commit `eed48e0` implementa a engenharia e os testes. A branch de trabalho é `feature/data-engineering`. O histórico pode ser conferido por `git log --oneline --all`. O conjunto de evidências inclui o manifesto local em `data/manifests/dataset_manifest.json`, o recibo de exportações e a revisão por SQL. [Resultados dos testes](../reports/validations/testes.json) · [Recontagem independente](../reports/validations/revisao_independente.json) · [Cotejo de execuções](../reports/validations/reproducao.json)

## K. Responsabilidade humana e assistência de IA

Pedro forneceu o escopo, a identificação do responsável, a divisão de módulos e os critérios de aceite. Ele solicitou explicitamente a priorização da HAM10000, a preservação dos originais, a separação por lesão e a distinção entre responsabilidade humana e execução automática. O Codex pesquisou as fontes, leu o material de apoio, escreveu e executou o código, efetuou transferências, produziu métricas, testes, commits e documentos. As validações registradas são automatizadas. A sessão não contém evidência de inspeção manual das imagens, de revisão individual do código por Pedro ou de aprovação docente. A leitura crítica, a defesa oral, a homologação e a adoção das decisões pela equipe permanecem com os responsáveis humanos.

## Validação final para integração

Pedro solicitou a revisão individual dos seis vínculos e a conferência dos 19 produtos, com preservação das divisões acadêmicas. O Codex executou a leitura dos arquivos, reconstruiu os componentes HAM, conferiu a quarentena de 12 unidades e seus 13 registros de imagem, recontou os dados dos cartões e executou 58 testes. A recontagem foi feita por código separado do construtor. A revisão humana do PR, dos gráficos e da interpretação coletiva permanece com Pedro e a equipe. [Evidências do aceite](../reports/multibase/aceite_independente.json)

## Homologação automatizada da revisão multibase 1.1

Por solicitação de Pedro, o Codex recontou as seis fontes, confrontou as planilhas e o backlog com os arquivos, corrigiu a perda do nome diagnóstico, testou falhas de entrada e interrupção de exportação e produziu os anexos de B11, B12 e B17. O recibo discrimina os 78 casos executados, incluindo 16 que usam dados locais. Compete a Pedro revisar o PR e defender os grãos e a quarentena. A equipe ainda deve aprovar qualquer regra de exposição solar e apresentar as interpretações dos cartões. [Relatório de homologação](auditoria_independente_final_modulo1.md)
