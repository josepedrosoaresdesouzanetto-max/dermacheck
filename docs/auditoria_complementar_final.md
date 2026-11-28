# Auditoria complementar de engenharia e qualidade

**Conclusão.** A HAM10000 v4.0 conserva 10.015 imagens, 7.470 identificadores de lesão e todos os rótulos originais. A principal correção é a unidade de separação para avaliação futura. A versão inicial podia colocar em partições diferentes imagens que uma revisão científica vinculou à mesma lesão. O contrato 1.1 forma 7.450 grupos técnicos. A mudança afeta o valor de `split_group` em 27 linhas. O BI conserva exatamente os bytes da versão anterior.

A referência anterior é o commit `fb8cf43`. A auditoria usou o CSV original, os dois ZIPs, as três interfaces de consumo e duas listas externas identificadas por hash. As verificações foram executadas por Codex com recontagens independentes do código principal. A revisão visual das miniaturas nesta execução foi feita por IA. A homologação humana e a adjudicação clínica permanecem em aberto.

## Antes e depois

| Medida | Antes | Depois |
|---|---:|---:|
| Linhas de metadados / imagens decodificadas | 10.015 / 10.015 | 10.015 / 10.015 |
| IDs de lesão / lesões que aparecem várias vezes | 7.470 / 1.956 | 7.470 / 1.956 |
| Pares de JPEGs iguais em SHA-256 | 2 | 2 |
| Grupos com discordância interna de dx / dx_type | 0 / 0 | 0 / 0 |
| Lesões com mais de uma localização / subcoleção | 2 / 9 | 2 / 9 |
| Imagens com idade, sexo e localização ausentes ao mesmo tempo | 47 | 47 |
| Grupos técnicos de partição | 7.470 | 7.450 |
| Pares ligados entre IDs de lesão distintos | 0 | 20 |
| Imagens com métricas de detalhe, exposição e artefatos | sem essas métricas | 10.015 |
| Testes aprovados | 34 | 50 |

A contagem distinta de lesões continua baseada no identificador **publicado**. O número de grupos de partição é uma precaução metodológica. Não permite estimar quantas pessoas ou lesões biológicas há no conjunto. [Comparação de hashes](../reports/validations/comparacao_complementar.json) · [Auditoria do pipeline](../reports/validations/audit.json)

## Duplicação, confirmação e classificação

Reutilizamos o dHash de 64 bits, a distância média RGB em miniaturas de 32 × 32 e o SHA-256 dos JPEGs. Também calculamos o SHA-256 das dimensões e dos pixels RGB decodificados. A busca por igualdade de bytes e de pixels percorre o inventário inteiro, independentemente do filtro perceptual. Os dois pares exatos têm IDs de imagem diferentes, classe nv, referência histológica, um único lesion_id em cada par e distância zero nas duas métricas locais. A igualdade dos pixels encontrou os mesmos dois pares.

| Evidência | Pares | Interpretação para os consumidores |
|---|---:|---|
| dHash com distância até 2 | 2.051 | Triagem ampla. 979 pares têm classes diferentes. Similaridade isolada não estabelece erro de classificação. |
| Triagem anterior com distância RGB até 4 entre os candidatos | 15 | Inclui os dois pares exatos e 13 pares próximos de bytes distintos. Todos já estavam agrupados pela lesão publicada. |
| Pares classificados como duplicações omitidas pela revisão externa | 18 | Os IDs existem nos JPEGs e no CSV. Todos atravessam chaves de lesão. Doze têm classe nv e seis têm bkl em ambos os lados. |
| Pares inconclusivos na revisão externa | 2 | Ambos nv e com IDs de lesão diferentes. Os autores consideram possível aquisição em momentos distintos. União somente para particionamento. |

A revisão externa é de Abhishek e colaboradores (*Scientific Data*, 2025). Os dois CSVs dos autores foram obtidos de um commit fixo e verificados por SHA-256 a cada execução. Nos 18 pares publicados, a distância dHash local varia de 2 a 35 e o erro RGB médio de 5,09 a 27,17. Apenas dois passariam pela primeira etapa de dHash e nenhum passaria pelo filtro RGB anterior. As miniaturas locais mostram, por exemplo, diferenças de enquadramento e exposição entre vistas semelhantes. A inspeção permite confrontar os arquivos citados e os IDs, sem acesso à história clínica. [Artigo, figuras 5 e 6](https://doi.org/10.1038/s41597-025-04382-5) · [Listas de pares dos autores no commit utilizado](https://github.com/kakumarabhishek/Corrected-Skin-Image-Datasets/tree/ac655ac5a5b93264c57d69d6d520778d915bfc89/DermaMNIST/HAM10000_DuplicateConfirmation/AnalysesOutputFiles)

A tabela local `reports/private/pair_evidence.csv` inclui 2.069 pares únicos na união das buscas. Contém os dois IDs de imagem e de lesão, classes, métodos, hashes dos bytes, igualdade de pixels, distância dHash, erro RGB, evidência externa, escore publicado e consequência para a partição. As contagens das buscas se sobrepõem. Ao todo, 35 pares recebem vínculo de partição, incluindo os 15 já mantidos juntos pela chave publicada.

Dentro dos 7.470 IDs de lesão, cada grupo apresenta um único rótulo e um único método de confirmação. Entre os 18 pares externos há **três pares bkl com métodos distintos**, um consenso/histologia e dois consenso/confocal. A classe concorda e os registros não permitem escolher um método único para a entidade presumida. Mantivemos ambos os métodos e suas proveniências. Entre todas as imagens, histologia é o método em 5.340, seguimento em 3.704, consenso em 902 e confocal em 69. Todos os casos de seguimento são nv e todos os confocais são bkl. O método continua excluído das variáveis candidatas a predição. [Cruzamento classe × método](../reports/tables/confirmation.csv)

## Investigação anatômica e de procedência

| Caso no CSV original | Evidência por subcoleção | Classificação e ação |
|---|---|---|
| Lesão A, três imagens | Duas vistas de vidir_modern registram chest. Uma de vidir_molemax registra trunk. As três têm mel e histo. | **Divergência explicável** pela diferença de especificidade entre peito e tronco. Conservar as três descrições. |
| Lesão B, três imagens | Duas vistas de vidir_modern registram back. Uma de vidir_molemax registra trunk. As três têm mel e histo. | **Divergência explicável** pela diferença de especificidade entre dorso e tronco. Conservar as três descrições. |

Essas classificações descrevem a compatibilidade entre termos. A razão histórica do preenchimento e o local anatômico exato não podem ser comprovados com a imagem dermatoscópica isolada. Os dois casos estão entre as nove lesões presentes em vidir_modern **e** vidir_molemax. Oito dessas nove têm três imagens e uma tem duas. Todas têm mel e histo. A tabela local `reports/private/lesion_cases.csv` reproduz as 26 linhas envolvidas, com os IDs, valores originais e indicadores de divergência. A exclusão das vistas ou a escolha automática de uma coleção faria a equipe perder informação. Para qualquer subtotal por coleção ou localização, recalcule as lesões distintas no contexto do filtro.

## Qualidade visual

Os 10.015 JPEGs passaram por leitura completa com CRC, verificação do formato e decodificação. Todos são RGB, 600 × 450 pixels. As métricas cobrem a imagem inteira. O detalhe foi estimado pela variância do Laplaciano em luminância com resolução fixa de 150 × 112. Para exposição, medimos a luminância média e as frações de pixels próximos aos extremos (0–5 e 250–255 na escala 0–255). Para detectar possíveis bordas ópticas, medimos a fração escura nos quatro cantos. Para estruturas finas e escuras, medimos a fração de pixels com resíduo acima de 30 após fechamento morfológico de 5 × 5.

| Sinal de triagem | Limiar observado na amostra | Imagens |
|---|---:|---:|
| Pouco detalhe / possível desfoque | variância do Laplaciano ≤ 26,726 | 101 |
| Luminância média baixa | ≤ 112,508 | 101 |
| Luminância média alta | ≥ 202,009 | 101 |
| Escurecimento nos cantos | fração ≥ 0,8143 | 101 |
| Estruturas finas escuras | fração ≥ 0,08734 | 101 |

Os pontos de corte são os percentis 1 ou 99 do próprio acervo. Servem para priorizar inspeção. Há **479 imagens distintas com algum sinal**, e 24 têm dois ou mais. Em uma inspeção dirigida, foram abertas duas miniaturas extremas por critério. As duas com maior escurecimento nos cantos mostram bordas escuras. Nas duas com maior resíduo de estruturas finas, veem-se pelos. As duas de menor luminância correspondem a vistas da mesma lesão com área central escura. Esse último caso ilustra por que a média de luminosidade não basta para declarar subexposição. A variância do Laplaciano também responde à textura intrínseca, ao tamanho do objeto e ao contraste. As 479 imagens estão disponíveis para revisão humana. A auditoria preservou todas. [Limiares exatos](../reports/tables/visual_flags.csv)

## Representatividade e dados ausentes

| Subcoleção | Imagens | Idade mediana preenchida (anos) | % nv | % com sexo female | % sem localização |
|---|---:|---:|---:|---:|---:|
| rosendahl | 2.259 | 60 | 35,55 | 39,93 | 0,58 |
| vidir_modern | 3.363 | 50 | 54,48 | 45,05 | 6,16 |
| vidir_molemax | 3.954 | 50 | 94,08 | 48,36 | 0,25 |
| vienna_dias | 439 | 40 | 79,73 | 50,80 | 0,91 |

Os percentuais usam todas as imagens da respectiva subcoleção, incluindo as ausências. As classes variam de 115 imagens df (1,15%) a 6.705 nv (66,95%). Dos locais identificados, acral tem sete imagens e back tem 2.192. A idade aparece em incrementos de cinco anos, incluindo 39 registros no valor publicado zero. Foram observados 5.406 registros male, 4.552 female e 57 unknown. Repetições da lesão ponderam os percentuais por imagem. A tabela de estratos também fornece lesões distintas por célula.

As 47 imagens com as três ausências são todas de vidir_modern, sendo 37 nv e dez bkl. Excluir casos incompletos afetaria as coleções e classes de forma desigual. Os sinais visuais também se distribuem de maneira desigual: 95 das 101 imagens sinalizadas por cantos escuros pertencem a vidir_modern e 56 das 101 sinalizadas por estruturas lineares pertencem a vidir_molemax. Esses resultados descrevem a composição observada. Não há dados de paciente, fototipo ou população-alvo suficientes para explicar as causas, estimar prevalência ou verificar equidade por tom de pele. [Estratos e denominadores](../reports/tables/strata.csv) · [Padrões de ausência](../reports/tables/missing_patterns.csv)

## Correções, mitigação e pendências

| Situação | Evidência e impacto | Decisão executada |
|---|---|---|
| **Corrigido**: junção implícita na validação de partições | Reproduzido com três registros. Quando a entrada já tinha partition, Pandas juntava por imagem e partição. Uma linha em conflito desaparecia e uma divisão inválida passava. | Seleção explícita das três chaves e junção exclusivamente por image_id. O teste injeta uma partição antiga e exige rejeição da sobreposição. |
| **Corrigido**: verificador aceitava chave de agrupamento nula | Uma imagem com grupo nulo podia passar se não houvesse outra imagem nessa condição na partição oposta. | Rejeição explícita de chaves ausentes ou vazias. Testes independentes para imagem, lesão e grupo. |
| **Mitigado**: partições com pares semelhantes ligados a IDs diferentes | Os 20 pares externos tinham grupos separados na entrega inicial. | Componentes conectados para o particionamento, incluindo os dois casos incertos por precaução. Nenhum rótulo ou ID de origem foi alterado. |
| **Mitigado**: triagem visual limitada à integridade | As verificações iniciais mediam decodificação e imagem constante. | Indicadores por imagem e fila de revisão reproduzível, sem descarte. |
| **Em aberto**: causa de diferenças anatômicas e de confirmação | Fontes registram níveis de descrição distintos e três pares externos têm método discordante. | Preservar procedência e métodos. A resolução clínica exigiria documentação adicional. |
| **Em aberto**: cobertura de todas as duplicações, pacientes, qualidade clínica e representatividade | O artigo examinou candidatos selecionados. Métricas locais têm falsos positivos e podem omitir transformações. | Sem deduplicação automática, certificação clínica ou extrapolação populacional. |

## Testes, reprodução e impacto por módulo

Na linha de base, os 34 testes existentes foram reexecutados. O conjunto atualizado tem 50 casos, 41 portáveis e nove de integração real. A ampliação cobre sobreposição mascarada, chaves ausentes, alteração controlada de nitidez e luminância, sinais de borda e estruturas finas, igualdade de pixels, referência externa desconhecida, transitividade de grupos, cardinalidade de imagens, denominadores e conflitos de origem. Os testes de esquema e releitura de CSV/Parquet continuaram ativos. [Resultados das execuções](../reports/validations/testes_complementares.json)

O clone de verificação partiu do repositório remoto, sem dados, em um novo ambiente virtual Python 3.13, com dependências fixadas e novo download dos originais. O commit de implementação foi aplicado nesse clone. A CLI completa verificou as referências, gerou as saídas e releu as interfaces nos dois ambientes. Uma segunda verificação em SQLite e zipfile recontou chaves e rótulos e recalculou os 10.015 hashes. O comparador conferiu os bytes das 15 saídas históricas arquivadas e das 22 saídas atuais nos dois ambientes. Entre as saídas antigas mudaram dois Parquets e o resumo de auditoria. Sete tabelas foram acrescentadas. Todos os campos dos Parquets, exceto a chave técnica de partição, foram comparados linha a linha com a versão anterior. [Evidência antes/depois, SHA-256 e segunda execução](../reports/validations/comparacao_complementar.json)

Para reproduzir, execute `dermacheck all`, `python -m pytest -q` e `python -m ruff check .`. O cotejo histórico pode ser repetido com `python scripts/compare_audits.py --baseline data/history/fb8cf43 --clean <raiz-da-segunda-execucao>`. A cópia histórica das saídas foi preservada na máquina de entrega. Em outra máquina pode-se usar como baseline uma raiz reconstruída no commit original. A linha de base e as referências por imagem ficam fora do Git.

- **EDA e explicabilidade** mantêm chaves e campos descritivos. Podem auditar diferenças entre coleções, métodos e sinais de qualidade por imagem.
- **BI** mantém o CSV byte a byte. As contagens continuam por image_id ou lesion_id conforme a pergunta.
- **ML futuro** deve ler o novo Parquet, refazer ou revalidar partições históricas com `check_partition` e manter cada split_group em uma única partição. Não foi treinado modelo.
- **Documentação** deve distinguir 7.470 IDs de lesão e 7.450 grupos técnicos, e identificar sempre o denominador das estatísticas e a origem da revisão.
