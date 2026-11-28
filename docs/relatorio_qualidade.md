# Auditoria de qualidade da HAM10000

A auditoria complementar incorporou a revisão publicada de duplicações, mediu nitidez, exposição e sinais de artefatos nos 10.015 JPEGs e investigou as divergências por registro. Há 479 imagens na fila de triagem. Os 20 pares externos entre IDs de lesão diferentes agora permanecem na mesma partição. As contagens de dHash abaixo identificam a busca local original. [Auditoria complementar e evidências](auditoria_complementar_final.md)

**População auditada.** O CSV e os dois ZIPs da versão 4.0 contêm 10.015 observações por imagem e 7.470 chaves distintas de lesão. A análise cobre a totalidade desses arquivos. O rótulo válido significa conformidade com a taxonomia publicada. A revisão de mérito clínico de cada rótulo está fora desta auditoria.

| Classe | Imagens | % das imagens | Lesões distintas |
|---|---:|---:|---:|
| nv | 6.705 | 66,95 | 5.403 |
| mel | 1.113 | 11,11 | 614 |
| bkl | 1.099 | 10,97 | 727 |
| bcc | 514 | 5,13 | 327 |
| akiec | 327 | 3,27 | 228 |
| vasc | 142 | 1,42 | 98 |
| df | 115 | 1,15 | 73 |

O grupo mais frequente tem cerca de 58 vezes o número de imagens do menor grupo. Mudar o denominador para lesões altera as proporções. As classes da publicação estão presentes e cada lesão tem um único valor de dx. [Contagens por classe](../reports/tables/classes.csv)

![Participação de cada classe nos totais de imagens e lesões](../reports/figures/classes_por_unidade.png)

**Completude.** Encontramos 57 idades vazias e 291 ocorrências de unknown, das quais 57 em sexo e 234 em localização. Por imagem, 9.761 registros têm todos os campos, 207 têm um campo ausente e 47 têm três. Os 57 casos de idade ausente pertencem às classes nv (45), bkl (10) e mel (2). Para localização, nv reúne 196 ausências, o equivalente a 2,92% das suas imagens. Preservar nulos permite medir esse padrão antes de restringir a amostra. [Completude](../reports/tables/completeness.csv) · [Ausência por classe](../reports/tables/missing_by_class.csv) · [Ausências por linha](../reports/tables/missing_fields_per_row.csv)

**Validade e relações.** O leitor exigiu oito campos e quantidade correta de valores em cada linha, IDs no padrão do depósito, unicidade de imagem e categorias reconhecidas. As idades preenchidas têm mediana de 50 anos. Os valores observados vão de 0 a 85 e já chegam discretizados. Não há linhas integralmente duplicadas nem IDs de imagem repetidos. Entre as lesões, 1.956 aparecem mais de uma vez, abrangendo 4.501 imagens. Duas têm mais de uma localização (chest/trunk ou back/trunk) e nove têm mais de uma coleção de origem. Os valores podem refletir níveis de descrição ou fontes de aquisição distintas. A evidência por lesão fica em `reports/private/within_lesion.csv`. [Distribuições](../reports/tables/distributions.csv) · [Auditoria estruturada](../reports/validations/audit.json)

**Integridade e privacidade dos JPEGs.** Cada referência encontrou um membro de ZIP com leitura completa, CRC válido e decodificação em RGB, 600 × 450 pixels. Zero órfãos, ausentes, ilegíveis ou imagens de luminância constante. A inspeção de contêiner não encontrou entradas EXIF, tag GPS, XMP, contêiner Photoshop/IPTC ou comentário JPEG pelos métodos implementados. Esses testes não detectam informações desenhadas nos pixels, não avaliam nitidez clínica nem garantem anonimato. O inventário local tem uma linha por arquivo com caminho, tamanho, SHA-256 e demais resultados. [Formatos](../reports/tables/image_formats.csv)

**Duplicação e similaridade.** SHA-256 detectou dois pares idênticos sob nomes diferentes. Cada par compartilha a lesão e o rótulo. Para triagem de semelhança, comparamos o dHash de 64 bits de todas as imagens. Há 2.051 pares com distância de Hamming até dois, dos quais 979 diferem no rótulo. A colisão de um descritor curto em fundos semelhantes torna esse sinal insuficiente para questionar um rótulo. Um segundo filtro exige erro absoluto médio de até quatro níveis de intensidade entre miniaturas RGB de 32 × 32 (escala 0–255). Restam 15 pares, incluindo os dois exatos. Todos estão dentro da mesma lesão e têm o mesmo dx. Os 13 restantes são candidatos a revisão, sem exclusão automática. Os limiares são critérios operacionais para triagem de imagens alinhadas e não possuem validação clínica. Rotações, recortes, mudanças de escala ou exposição podem escapar. [Resultados agregados](../reports/validations/audit.json)

**Representatividade.** As coleções vêm de Viena, Áustria, e Queensland, Austrália, com contextos de encaminhamento e aquisição diferentes. A amostra selecionada de imagens dermatoscópicas limita extrapolações para a população brasileira ou fotos de celular. A unidade observada oferece 5.406 registros male, 4.552 female e 57 sem essa informação. Não há identificador de paciente nem campo de tom de pele ou fototipo. Não é possível medir cobertura ou equidade por tom de pele com estes dados. A subcoleção vidir_molemax concentra 3.720 imagens nv em 3.954 registros. O método de confirmação também varia por classe. Todas as 3.704 imagens com follow_up têm dx igual a nv. Esses padrões motivam o bloqueio de coleção e dx_type como atributos. [Publicação](https://doi.org/10.1038/sdata.2018.161) · [Coleção por classe](../reports/tables/collection_classes.csv)
