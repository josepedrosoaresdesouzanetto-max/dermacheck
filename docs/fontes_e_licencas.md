# Fontes, versões e direitos de uso

A auditoria complementar usa duas listas externas de duplicações de Abhishek e colaboradores. O código fixa o commit `ac655ac5a5b93264c57d69d6d520778d915bfc89` e os dois SHA-256. As listas ficam localmente em `data/references/duplicate_review/`. Os termos do depósito HAM10000 continuam aplicáveis aos JPEGs e aos metadados de origem. [Estudo](https://doi.org/10.1038/s41597-025-04382-5) · [Repositório dos autores](https://github.com/kakumarabhishek/Corrected-Skin-Image-Datasets)

**Base adotada.** Philipp Tschandl depositou a HAM10000 no Harvard Dataverse. Fixamos a versão 4.0, com metadados em CSV original e as duas partes de imagens de treinamento. A API representa a tabela ingerida pelo nome `HAM10000_metadata.tab`. O parâmetro `format=original` entrega o CSV de oito colunas. O arquivo de metadados usado é o de ID 4338392. A versão inclui outros arquivos de teste e segmentação com finalidades diferentes. O recorte do módulo abrange os três originais de treinamento. [Depósito e citação](https://doi.org/10.7910/DVN/DBW86T) · [Catálogo da versão 4.0](https://dataverse.harvard.edu/api/datasets/:persistentId/versions/4.0?persistentId=doi:10.7910/DVN/DBW86T)

| Publicação consultada em 28/11/2026 | Disponibilidade e decisão |
|---|---|
| Harvard Dataverse, Philipp Tschandl, v4.0 | API pública e três arquivos acessados sem credencial. MD5 e tamanhos oficiais conferidos. Termos de uso registrados no catálogo. |
| ISIC, desafio 2018, tarefa 3 | Página pública lista imagens, rótulos e tabelas suplementares em pacotes separados. Declara CC BY-NC para essa tarefa. Referência cruzada do protocolo. |
| Kaggle, K Scott Mader, versão 2 | Catálogo público indicou CC BY-NC-SA 4.0. A página está disponível. Os arquivos do espelho e seus requisitos de download não foram usados ou testados. Versão e licença são específicas do espelho. |

[ISIC Challenge Data, seção 2018](https://challenge.isic-archive.com/data/) · [Espelho Kaggle](https://www.kaggle.com/datasets/kmader/skin-cancer-mnist-ham10000) · [Consulta pública ao catálogo Kaggle](https://www.kaggle.com/api/v1/datasets/list?search=skin-cancer-mnist-ham10000)

**Crédito nas análises.** HAM10000, ViDIR Group, Department of Dermatology, Medical University of Vienna. Tschandl P., Rosendahl C. e Kittler H. (2018), *The HAM10000 dataset, a large collection of multi-source dermatoscopic images of common pigmented skin lesions*, Scientific Data 5, 180161. Identificar o depósito, a versão, a licença e os tratamentos deste projeto junto aos resultados. [Artigo original](https://doi.org/10.1038/sdata.2018.161)

A licença do depósito permite o uso e a adaptação para fins não comerciais, com atribuição e indicação das alterações ao compartilhar. A finalidade educacional aqui definida é compatível com essa condição. Uma distribuição futura deve preservar os créditos e verificar a finalidade. A licença do artigo é CC BY 4.0. A equipe ainda deve decidir em conjunto a licença do código e verificar os termos institucionais. [Licença dos dados](https://creativecommons.org/licenses/by-nc/4.0/) · [Licença do artigo](https://creativecommons.org/licenses/by/4.0/)

Os originais, as linhas individuais, os pares candidatos e o PDF da instituição ficam fora do Git. `scripts/archive_references.py` preserva localmente o catálogo com os termos e o artigo XML. Os manifestos locais em `data/manifests/` identificam os arquivos por hash. Os membros JPEG herdam fonte, versão, data e licença do ZIP apontado por `archive` no inventário local.
