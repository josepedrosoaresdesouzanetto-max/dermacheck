# Fluxo de dados e linhagem

```mermaid
flowchart TD
  A[Catálogo Harvard v4.0] --> B[CSV original e dois ZIPs]
  B --> C[Tamanho, MD5 publicado e SHA-256 local]
  C --> D[Validação das oito colunas e normalização]
  C --> E[CRC, decodificação JPEG, hashes e metadados embutidos]
  D --> F[Junção um para um por image_id]
  E --> F
  F --> G[Auditoria por lesão, ausências e pares de imagens]
  G --> H[Parquet EDA e ML, CSV BI]
  G --> I[Tabelas agregadas e evidências locais por imagem]
  H --> J[Recibo de hashes e releitura dos produtos]
  I --> J
```

`source.py` identifica a publicação e verifica o download. `metadata.py` define os domínios desta versão, a coerção de tipos e o contrato de agrupamento. `images.py` lê o JPEG diretamente do ZIP, calcula SHA-256 e descritores de similaridade. `pipeline.py` reconcilia, agrega, exporta e relê. `cli.py` serializa execuções na mesma raiz com uma trava de sistema. A etapa intermediária usa um diretório temporário dentro de `data/`.

Uma falha antes da promoção preserva a versão aceita anterior. Na promoção de vários arquivos, o recibo anterior é retirado e o novo só fica disponível após todas as substituições individuais. Os consumidores devem executar `validate` e trabalhar sobre uma entrega estável, fora de uma preparação concorrente. Preservam-se as chaves da fonte e os nomes de arquivo dentro dos ZIPs. O inventário por imagem liga o membro, seu tamanho e SHA-256 ao contêiner e ao manifesto. O log de regras informa população, alterações, motivo e perdas por regra.
