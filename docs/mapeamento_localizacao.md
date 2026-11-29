# Equivalência anatômica

O campo local_anatomico conserva o texto fornecido. O campo regiao_corpo conserva a classificação acadêmica em cabeca_pescoco, tronco, membro_superior, membro_inferior, acral ou genital_oral, quando disponível. O de-para exporta cada combinação efetivamente observada, inclusive ausência, e o seu número de imagens. [Tabela de equivalência completa](../reports/multibase/localizacao.csv)

O gerador do curso reconhece palavras inteiras em inglês em ordem de prioridade. Por exemplo, FACE e Head and neck resultam em cabeca_pescoco, BACK em tronco, FOREARM em membro_superior e FOOT em membro_inferior. Ao consolidar imagens, regiões conhecidas conflitantes tornam-se nulas e geram registro no arquivo de conflitos. Essa regra afetou duas unidades do ISIC 2019. A conferência conserva a terminologia original para permitir futura revisão anatômica.
