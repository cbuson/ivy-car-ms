# Aquisição CAR — MS exclusivamente

Data de verificação: 27/11/2026. Nenhum arquivo oficial CAR foi recebido nesta etapa.

- SICAR: https://consulta.car.gov.br/ e https://consultapublica.car.gov.br/publico/municipios/downloads (acesso não concluído; DNS/redirect).
- WFS federal documentado por fonte técnica independente: https://geoserver.car.gov.br/geoserver/sicar/wfs ; camada `sicar:sicar_imoveis_ms` (não validada ao vivo). Usar para consulta seletiva, não para espelhamento massivo. Temas ambientais: obter pelos canais oficiais de download, respeitando os controles de acesso.
- CAR-MS: https://www.pinms.ms.gov.br/arcgis/rest/services/IMASUL/car_lim_propriedade/MapServer/8 ; metadados públicos consultados, incluindo campo `codigosicar` e geometria polygon. Os demais endpoints estaduais já constam de `data/online-sources.json`. Nenhuma consulta de geometria validada.

## Importação

Preservar ZIP original fora da pasta de publicação. Instalar dependências em ambiente Python separado (`pip install fiona shapely pyproj`). Usar apenas arquivos públicos de origem confirmada, com autorização de uso local. Exemplo de comando (substituir data e caminho):

```
python scripts/importar_car.py CAMINHO_DO_ZIP --fonte federal --tema imovel --data-fonte desconhecida --origem https://consulta.car.gov.br/ --confirmar
```

Temas: imovel, app, rl, veg, consolidado, restrito, servidao. Para ZIP com vários shapefiles, indicar `--camada` com o caminho interno exato. Para GPKG com várias camadas, indicar nome da camada. Arquivos GeoJSON, SHP e GPKG são lidos por Fiona. O script não baixa arquivos, não automatiza CAPTCHA, não altera os dados originais nem os perfis hexagonais. O recorte usa os limites municipais históricos disponíveis, não uma delimitação jurídica. Pode haver polígonos repetidos legítimos, sobreposições ou divergências; nenhuma deduplicação inferida. A inclusão no catálogo não prova autenticidade ou cobertura integral. O campo `VERSION.json` e checksums gerais devem ser revisados pelo mantenedor antes de distribuir cada nova versão. Dados originais e atributos privados não devem ser publicados.

Teste local: geometria sintética temporária com 4 registros, 2 aceitos, 2 excluídos, 1 recortado, atributo CPF removido. Nenhum registro sintético incorporado. Testes com dados reais, volume, limites, esquema e licenças ainda pendentes.
