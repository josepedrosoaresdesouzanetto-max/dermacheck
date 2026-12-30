# Repasse da Pessoa 4

A versão de referência para preparação continua sendo a multibase 1.1. Esta pasta acrescenta uma derivação analítica. Consulte o [PR 5](https://github.com/josepedrosoaresdesouzanetto-max/dermacheck/pull/5). Use a tabela de 19.874 lesões para análises por lesão e a tabela de 24.323 unidades para conciliação. Não junte dados por id_grupo isolado. Evite duplicar lesões por modalidade. Para modelagem, consulte a partição protegida da 1.1. Não use a divisão desta derivação para substituir a proteção da engenharia.

O responsável pelo consumo deve confirmar abertura local, contagem e hash. A coordenação define onde registrar o acesso restrito. Mantenha o Parquet e o suplemento fora de repositórios e mensagens. Sem acesso aos dados, a equipe pode revisar as tabelas agregadas. As comparações são descritivas. Ajustes, classificadores, painel, ranking e decisões clínicas não foram executados neste repasse.

## Para Raíla

Oi, Raíla! Finalizei a parte técnica de B15 a B17. O relatório, as tabelas e os testes estão em https://github.com/josepedrosoaresdesouzanetto-max/dermacheck/pull/5. A base limpa tem 19.874 lesões documentadas. O B16 já inclui as 15 regiões e uma proposta de indicador solar, ainda para validação do professor. Pode confirmar a pasta restrita para a base e o suplemento e se a Pessoa 6 já consegue reproduzir a versão 1.1?

## Para o Trello

**B15.** Base limpa com 19.874 lesões documentadas, chave por fonte e unidade, modalidades agregadas e trilha de 24.323 unidades acadêmicas. Decisões e diferenças da primeira foto registradas. Falta confirmar acesso à base restrita. https://github.com/josepedrosoaresdesouzanetto-max/dermacheck/pull/5

**B16.** Validados sexo, idade zero e faixas. Tabela de 45 entradas com 15 categorias e preservação das seis anteriores. Indicador solar indireto com alternativa e desconhecidos. Aguardando validação metodológica do professor. https://github.com/josepedrosoaresdesouzanetto-max/dermacheck/pull/5

**B17.** Recontadas as 257 linhas originais. Anexos de comparação geral, por fonte e por biópsia incluem os fatores novos. As diferenças dependem da composição da amostra. Interpretação no relatório. https://github.com/josepedrosoaresdesouzanetto-max/dermacheck/pull/5

## Para o professor

Professor, submeto à sua avaliação a proposta de 15 categorias anatômicas e de indicador de exposição habitual potencial. A regra principal diferencia cabeça e pescoço de regiões com outros padrões de exposição, preservando locais ambíguos como desconhecidos. Uma análise alternativa inclui o antebraço. Nenhuma regra estima a dose individual. Poderia confirmar a adequação dessa definição e do uso de consenso em lugar da primeira fotografia nos casos conflitantes? O relatório identifica as diferenças e os denominadores.

## Para a apresentação

Minha contribuição foi integrar as seis fontes, distinguir imagens, unidades acadêmicas e lesões documentadas e preparar a base com uma linha por lesão. Também documentei a padronização anatômica e conferi os resultados por fonte e confirmação. O percentual de alvos positivos passou de 44,0% no recorte documentado para 64,7% entre as biópsias. Essa diferença mostra por que precisamos explicar quem entrou em cada comparação.
