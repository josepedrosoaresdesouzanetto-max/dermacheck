# Relatório técnico de engenharia de dados

**Atualização do contrato 1.1.** Os resultados da entrega inicial nas seções seguintes formam a linha de base. A auditoria complementar registra as alterações em dois Parquets, a correção do verificador de partições, 50 testes e a reprodução em clone independente. A versão atual mantém os dados de origem e incorpora evidência publicada de duplicações no agrupamento. [Relatório complementar](auditoria_complementar_final.md)

DermaCheck · Projeto Integrador FAP 2026 · Módulo 1 · 28 de novembro de 2026

## 1. Resumo executivo

O módulo entrega três interfaces reconciliadas com os originais da HAM10000 v4.0. As 10.015 linhas de entrada correspondem a 10.015 JPEGs e 7.470 lesões distintas. O trabalho preservou todas as linhas, registrou duas duplicações exatas por pares e produziu evidências por arquivo. A aptidão demonstrada é para reutilização acadêmica sob as condições documentadas.

## 2. Contextualização

O material Horizon atribui ao Módulo 1 coleta, organização, limpeza, padronização e documentação. Uma fotografia adicional da mesma lesão altera a distribuição por imagem e pode contaminar uma futura divisão aleatória. Por isso, o contrato entre os módulos especifica tanto a chave de imagem quanto a de agrupamento. [Diagnóstico e identificação do material de apoio](diagnostico_inicial.md)

## 3. Fontes selecionadas

O depósito acadêmico do Harvard Dataverse permite vincular cada arquivo a versão, checksum e termos de uso. A escolha recaiu sobre o conjunto de treinamento publicado por Philipp Tschandl. ISIC 2018 oferece pacotes suplementares com outra organização. O espelho Kaggle tem versão e declaração de licença próprias. A aquisição usa somente o depósito original. [Investigação de fontes e licenças](fontes_e_licencas.md)

## 4. Metodologia

A sequência executada compreendeu inventário do ambiente, seleção de fontes, transferência, validação de bytes, leitura estrita do CSV, inspeção integral dos ZIPs, padronização, reconciliação de chaves, busca de pares, exportação e releitura. Os resultados de fixtures permanecem nas evidências de software. Os números deste relatório vêm da execução sobre os originais.

## 5. Infraestrutura

Windows, Python 3.13.5 e ambiente virtual isolado. Pandas opera os contratos tabulares e o PyArrow implementa as interfaces Parquet. Pillow decodifica pixels e metadados, NumPy calcula assinaturas e diferenças entre miniaturas. A CLI usa curl, Git e GitHub CLI estão disponíveis. [Diagnóstico](diagnostico_inicial.md) · [Resolução de dependências](../requirements-lock.txt)

## 6. Inventário de dados

| Original | Tamanho em bytes | Conteúdo | SHA-256 dos bytes recebidos |
|---|---:|---|---|
| HAM10000_metadata.csv | 690.218 | 10.015 × 8 | `de17ec44cb25ea9c3f6378ba18d69224c740afd62e86ec2edc6a894d6aa663d3` |
| HAM10000_images_part_1.zip | 1.366.522.108 | 5.000 JPEGs | `6202a599129c2efe81c25aea8586d422eeda8a4fae5df49dd7b7bbf956d419db` |
| HAM10000_images_part_2.zip | 1.403.566.547 | 5.015 JPEGs | `9677f30118c21ecc667a147de369d89acb25efab046fd32f6b13ad677ce2d6d0` |

`data/manifests/dataset_manifest.json` guarda URLs, datas, licenças e MD5 publicados. Os JPEGs permanecem nos contêineres originais. O índice derivado `reports/private/image_inventory.parquet` identifica o ZIP e o hash de cada membro. O arquivo `data/manifests/references.json` inventaria as fontes documentais adquiridas separadamente.

## 7. Diagnóstico inicial

O CSV registra entradas ausentes de formas diferentes. A idade utiliza campo vazio, enquanto sexo e região anatômica utilizam unknown. A coluna dataset distingue quatro subcoleções. A leitura inicial como texto evita que o parser transforme marcadores antes de contá-los. O conjunto apresenta sete classes e zero rótulos ausentes. [Completude bruta e tratada](../reports/tables/completeness.csv)

## 8. Auditoria de qualidade

Foram identificados 1.956 grupos com imagens múltiplas, dois pares com SHA-256 idêntico, dois grupos com mais de uma região anatômica e nove com mais de uma coleção. Há 47 imagens com três variáveis descritivas ausentes simultaneamente. O inventário reconciliou todas as imagens, cada uma com decodificação completa. Frequências, percentuais, tipos, controles de privacidade e limitações da heurística constam do [relatório de qualidade](relatorio_qualidade.md).

## 9. Tratamentos realizados

| Problema | Ação | Justificativa | Registros afetados | Evidência |
|---|---|---|---:|---|
| Idade vazia | Representar por nulo | Preservar desconhecimento | 57 | transformations.csv, regra missing |
| Idade numérica escrita com decimal | Converter a inteiro anulável | Valores preenchidos são inteiros em anos | 9.958 | transformations.csv, regra integer |
| Sexo desconhecido | unknown → nulo | Tornar mensurável a ausência | 57 | completeness.csv |
| Localização desconhecida | unknown → nulo | Mesmo critério para BI e Parquet | 234 | completeness.csv |
| Espaços periféricos e caixa | Conferir e normalizar por domínio | Estabilizar comparações | 0 valores mudados por essas regras | transformations.csv |
| Repetição da lesão e pares idênticos | Conservar linhas e usar agrupamento | Evitar perda de rastreabilidade | 4.501 imagens em grupos repetidos | audit.json e similar_pairs.csv local |

## 10. Comparação antes e depois

O conjunto manteve 10.015 chaves de imagem, 7.470 chaves de lesão e todos os rótulos por imagem. As três colunas descritivas passaram a expressar ausência com nulos compatíveis com análise. A EDA ganhou os localizadores dos arquivos, uma chave de particionamento e o número de campos ausentes por linha. Nenhum valor foi imputado e nenhum arquivo de imagem foi regravado. [Transformações e contagens](../reports/tables/transformations.csv)

## 11. Arquitetura do pipeline

```mermaid
flowchart LR
  A[CSV e ZIPs originais] --> B[Hashes e inventário]
  B --> C[Auditoria tabular e de pixels]
  C --> D[Reconciliação por imagem e lesão]
  D --> E[EDA e ML em Parquet]
  D --> F[BI em CSV]
  E --> G[Recibo e validação]
  F --> G
```

A trava por raiz, o diretório de preparação e o recibo final controlam reexecuções e promoção. [Arquitetura e tratamento de falhas](arquitetura.md)

## 12. Dicionário e contrato

O dicionário define as oito variáveis de origem e as quatro auxiliares. O contrato declara o esquema de cada exportação, sua chave, formato e interpretação dos nulos. Ele traz exemplos de leitura, contagem e verificação de partições. [Dicionário](dicionario_dados.md) · [Contrato](contrato_dados.md)

## 13. Testes e validação

A suíte local compreende 34 casos, cinco sobre os dados reais. Os demais verificam condições que a base íntegra não exercita, como JPEG corrompido, chaves repetidas, IDs inválidos, CSV truncado e partições com sobreposição. A primeira execução integrada registrou dois testes com falha. Um comparava tipos diferentes no índice da série de rótulos. Outro leu a saída anterior enquanto a versão com distância de cor ainda estava em preparação. A correção alinhou os tipos na leitura independente e a verificação final rodou após o preparo. O Ruff também apontou importações e construções de dicionários, posteriormente corrigidas. [Evidência final](../reports/validations/testes.json) · [Aceite](aceite.md)

## 14. Limitações

A ausência de identificação por paciente impede medir independência nesse nível. Falta informação de fototipo e datas para inferir representatividade ou trajetórias temporais. Os domínios são fixados para esta versão. A triagem automática não esgota a inspeção visual ou a confirmação de rótulos.

## 15. Riscos metodológicos

A classe nv concentra 66,95% das imagens. A forma de confirmação e a origem de aquisição variam entre classes. Fotos repetidas ou idênticas podem receber peso desproporcional. Separar grupos antes de qualquer ajuste, reportar denominadores e revisar colisões antes de deduplicar são requisitos para análises futuras. [Distribuição e vieses](relatorio_qualidade.md)

## 16. Reprodutibilidade

Uma instalação isolada, os originais fixados por ID e as verificações de hash sustentam a reconstrução. Os dados e o inventário detalhado são produzidos localmente. [Comandos PowerShell](guia_reproducao.md) · [Verificação da segunda execução](../reports/validations/reproducao.json)

## 17. Integração com os demais módulos

EDA recebe metadados, localizadores e indicador de completude. ML recebe alvo, candidatos e agrupamento. Explicabilidade pode cruzar erros futuros com método e origem após a predição. BI recebe uma linha por imagem com as duas chaves de contagem. Documentação recebe as tabelas agregadas, os achados e as limitações necessárias para qualificar os resultados.

## 18. Conclusão técnica

As verificações sustentam o uso dos produtos pelo restante da equipe em estudos educacionais. A maior diferença prática está na unidade de análise. Usar uma linha por lesão exigiria definir explicitamente como selecionar vistas e como representar valores de localização divergentes. Os produtos preservam essa decisão para análises que realmente a exijam.

## 19. Referências

Tschandl, Rosendahl e Kittler, *Scientific Data*, 2018. [Artigo](https://doi.org/10.1038/sdata.2018.161) · [Depósito Harvard](https://doi.org/10.7910/DVN/DBW86T) · [ISIC 2018](https://challenge.isic-archive.com/data/) · [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)

## 20. Apêndices e evidências

As tabelas estruturadas, a suíte, o relatório individual e a matriz de aceite permitem repetir ou contestar cada conclusão. Os arquivos por imagem e as cópias de referência ficam na área local. [Tabelas](../reports/tables) · [Testes](../tests) · [Aceite](aceite.md) · [Contribuição individual](relatorio_contribuicao_individual.md)
