# Roteiro de apresentação • Pedro Netto

## Em 30 segundos

“Minha responsabilidade foi entregar a base de dados que os outros cinco módulos podem usar e conferir. A HAM10000 tem 10.015 imagens, mas representa 7.470 lesões. Essa diferença muda uma contagem no dashboard e muda como a equipe deve separar treino e teste. O Módulo 1 documentou a origem, conferiu os arquivos e entregou três bases com as chaves necessárias. Usei o Codex para implementar e executar o pipeline. Cada resultado que apresento pode ser verificado nos relatórios.”

## Em aproximadamente dois minutos

“A primeira decisão foi determinar quais arquivos pertenciam ao nosso estudo. Escolhemos a versão 4.0 do depósito original na Harvard. Baixamos o CSV de metadados e as duas partes das imagens de treinamento. Para cada arquivo, o pipeline confrontou o tamanho e o MD5 publicado. Em seguida, calculou SHA-256 para identificar a cópia que a equipe usou.

A unidade de trabalho ficou clara quando relacionamos os ZIPs à tabela. Cada linha tem uma imagem, mas 1.956 lesões aparecem em várias imagens. Encontramos até dois pares com bytes idênticos registrados sob nomes diferentes. Todos os registros foram preservados. A equipe pode estudar imagens ou lesões, desde que declare a unidade e use a chave apropriada.

Também medimos o que a base deixa de informar. Há 57 idades ausentes, 57 registros sem sexo conhecido e 234 sem localização conhecida. Em 47 imagens as três informações faltam juntas. Substituímos os marcadores de desconhecimento por nulos e documentamos a mudança. Nenhum dado foi inventado.

Para a EDA e a modelagem futura há arquivos Parquet. Para o BI existe um CSV. Uma regra de agrupamento impede que imagens da mesma lesão apareçam em partições diferentes quando o responsável pelo modelo valida a divisão. O método de confirmação fica fora dos atributos. Neste conjunto, todas as 3.704 imagens confirmadas por seguimento têm o mesmo rótulo, nv.

Encerramos com recontagem independente em SQL, testes automatizados e reprodução em um clone limpo. O efeito prático é que cada colega pode conferir de onde veio um número, repetir o tratamento e identificar quais conclusões a amostra permite.”

## Metodologia para uma pergunta de aprofundamento

Mostre a sequência **fonte → integridade → auditoria → tratamento → produtos → validação**. Abra primeiro o manifesto local. Selecione o CSV e mostre URL, versão e hash. Depois abra a tabela de classes e compare nv por imagem e por lesão. O gráfico explicita a mudança de denominador. Explique que o desbalanceamento é uma propriedade da amostra e que o valor não estima prevalência na população. [Gráfico por unidade](../reports/figures/classes_por_unidade.png)

Se pedirem para explicar um problema concreto, use a localização anatômica. Duas lesões aparecem com combinações chest/trunk ou back/trunk. As duas descrições podem refletir granularidades distintas. Corrigir o valor sem averiguar a origem esconderia a evidência. Para um indicador filtrado por região, a equipe deve recalcular a contagem distinta no contexto do filtro.

Para demonstrar reprodutibilidade, compare os dois manifestos de entrega, explique diferença entre o MD5 de conferência do depósito e o SHA-256 calculado localmente e consulte o resultado dos testes. A integridade dos bytes comprova identidade dos arquivos. A avaliação científica de uma análise futura depende de amostragem, agrupamento, métricas e revisão humana.

## Perguntas prováveis da banca

| Pergunta | Resposta baseada nas evidências |
|---|---|
| Por que a HAM10000? | Há publicação acadêmica, versão citável, termos de uso explícitos e chaves de imagem e lesão. Os três originais puderam ser obtidos da mesma publicação. |
| Como verificou a confiabilidade? | Fixamos versão, tamanho e MD5 oficiais. Reconstruímos hashes, decodificamos todos os JPEGs e reconciliamos imagens, chaves e classes. O resultado não atesta cada diagnóstico clínico. |
| Qual a diferença entre imagem e lesão? | Imagem é uma aquisição, lesão é a entidade indicada por lesion_id. Uma lesão pode ter várias vistas. A base não fornece uma chave de paciente. |
| Como investigou duplicações? | Verificamos linhas e IDs, hashes dos bytes e proximidade visual em duas etapas. Dois pares são idênticos. Outros 13 passaram o filtro estrito de semelhança sem igualdade binária. |
| Como tratou os valores ausentes? | Mantivemos 57 idades ausentes e convertemos unknown em nulo para sexo e localização. O arquivo de completude permite recalcular cada percentual. |
| Como evitou perda indevida? | Preservamos os originais. A reconciliação exige as mesmas 10.015 chaves e rótulos nas posições correspondentes e nenhum descarte por lesão repetida. |
| Como testou o pipeline? | Há 29 testes portáveis, incluindo entradas defeituosas, mais cinco de integração real. Na execução local e no clone limpo passaram os 34. |
| Como garantiu a reprodutibilidade? | A versão, os arquivos, os hashes, o código e as dependências estão identificados. O segundo download e a reconstrução em ambiente limpo produziram os mesmos hashes de saída. |
| Como preparou a base para ML? | dx é o alvo. Idade, sexo e localização são candidatos tabulares. O módulo inclui os grupos e um verificador de separação. O uso futuro pode exigir estudos específicos de viés. |
| Por que impedir dx_type como preditor? | O método é definido pelo processo de referência. Aqui, todos os registros follow_up pertencem a nv. Usar esse campo poderia antecipar o rótulo de forma incompatível com o cenário futuro. |
| Quais limites permanecem? | Duas origens geográficas, classes desiguais, ausência de identificador de paciente e de fototipo, similaridade visual aproximada e ausência de revisão clínica individual. |
| O que faria com mais recursos? | Revisaria manualmente pares candidatos, estimaria o desempenho do filtro em exemplos verificados e avaliaria uma base externa autorizada e documentada para medir diferenças de população. |
| Onde termina sua contribuição? | Minha responsabilidade é a fundação de dados. O Codex automatizou implementação, execução e documentação segundo o escopo que forneci. Os resultados dos módulos analíticos e sua avaliação pertencem aos demais integrantes. |

**Material para ter aberto.** [Relatório individual](relatorio_contribuicao_individual.md) · [Auditoria](relatorio_qualidade.md) · [Contrato](contrato_dados.md) · [Evidências de testes](../reports/validations/testes.json)
