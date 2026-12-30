# Comparação de arquiteturas e estratégias de treino

O ponto de comparação arquitetural é a mesma cabeça logística C=0,01, o mesmo peso inverso por classe e o mesmo treino agrupado. Sob essas condições, o SqueezeNet congelado obteve Macro F1 de 0,487 e a MobileNet congelada 0,482. A vantagem da configuração selecionada apareceu ao moderar os pesos das classes. Arquitetura e ponderação devem ser identificadas juntas ao citar o resultado.

| Configuração efetivamente treinada | Macro F1 validação | Acurácia balanceada | Recall mel | Precisão mel | Tempo do experimento com atributos disponíveis |
|---|---:|---:|---:|---:|---:|
| SqueezeNet congelado, peso inverso | 0,487 | 57,2% | 47,0% | 34,5% | 3,66 s |
| MobileNet congelada, peso inverso | 0,482 | 54,9% | 54,3% | 33,2% | 5,07 s |
| MobileNet congelada, peso uniforme | 0,482 | 44,1% | 35,4% | 49,2% | 4,84 s |
| MobileNet congelada, raiz do peso inverso | **0,534** | 53,4% | 45,7% | 38,7% | 4,97 s |
| Mesma cabeça com segunda vista de treino | 0,524 | 52,4% | 48,8% | 42,3% | 10,89 s |
| MobileNet com ajuste parcial, semente 2026 | 0,527 | 55,5% | 42,7% | 38,9% | 37,14 s |
| Mesmo ajuste parcial, repetição 2027 | 0,557 | 52,8% | 47,0% | 43,5% | 40,04 s |

Cada tempo inclui o ajuste, a avaliação de validação e o registro do candidato. Cada linha congelada refaz três ajustes nas dobras do treino e um no treino completo. O histórico de épocas e as probabilidades individuais ficaram disponíveis localmente. As tabelas públicas preservam as métricas por classe, configurações, sementes, versões dos dados, commit, uso de memória, tamanho e digest de cada modelo. [Registro completo](../reports/ml/fase2/experiments.csv)

O SqueezeNet 1.1 usa 512 atributos após média espacial da última concatenação Fire. A MobileNetV3 Small usa 576 após a última projeção. Os dois partem de pesos ImageNet. Cada implementação conserva a rotina de normalização e o recorte de 224 × 224 correspondentes aos pesos. O arquivo MobileNet tem 10.306.551 bytes, contra 4.956.208 do SqueezeNet. A cabeça selecionada ocupa 45.448 bytes. Os pesos são buscados na origem e conferidos por SHA-256. Os termos que acompanham modelos pré-treinados podem depender dos dados usados para treiná-los; o Git distribui as rotinas e os resultados agregados. [Pesos e transformações oficiais](https://docs.pytorch.org/vision/0.23/models/generated/torchvision.models.mobilenet_v3_small.html) · [Termos dos pesos](https://docs.pytorch.org/vision/0.23/models.html)

A MobileNet foi escolhida como alternativa compacta para testar extração e ajuste dos blocos finais na mesma arquitetura em CPU. EfficientNet-B0 e ResNet18 ficaram fora desta rodada. O experimento não determina o desempenho que essas duas famílias teriam na HAM10000.

## Ajuste fino, regularização e estabilidade

O prefixo congelado produz mapas de 96 × 7 × 7. Primeiro treinamos a cabeça linear, depois liberamos o último bloco residual e a projeção. Mantivemos as estatísticas de BatchNorm fixas. Usamos AdamW, taxas de 0,002 para a cabeça e 0,00035 para os blocos, decaimento de peso 0,01 e lotes de 48. Na busca interna, o limite foi de seis épocas e a paciência de duas. Ambas as sementes atingiram o limite. As melhores épocas por Macro F1 interno foram a quinta e a sexta; os pesos finais persistidos resultam de novo ajuste em todo o treino com essa duração. A temperatura dos modelos parciais usou a mesma dobra interna usada para escolher a época, uma fonte de otimismo na calibração. [Semente 2026](../reports/ml/fase2/tail-2026_epochs.csv) · [Semente 2027](../reports/ml/fase2/tail-2027_epochs.csv)

A vista extra usa reflexão horizontal e variações determinísticas entre −6% e +6% de brilho e contraste antes da transformação oficial. A cabeça congelada usa a imagem original e sua segunda vista no mesmo fold. O ajuste parcial sorteia uma das duas a cada visita de treino. A comparação controlada com a mesma cabeça congelada mostrou queda de 0,010 no Macro F1 da validação com a vista adicional, embora a média da CV interna subisse. Rotações e recortes adicionais ficaram fora desta implementação. [Protocolo](ml_protocolo_fase2.md)
