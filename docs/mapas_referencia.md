# Fundo de mapa e referências geográficas

- **Fundo local**: padrão inicial, funciona sem serviço externo.
- **OpenStreetMap padrão**: OSM Carto, blocos raster solicitados exclusivamente na vista atual.
- **OpenStreetMap cinza**: os mesmos blocos, com filtro visual para realçar as camadas temáticas. Não são fontes independentes.
- **Grade geográfica**: graus decimais WGS 84 / EPSG:4326, linhas adaptadas ao zoom, independente da malha hexagonal. As coordenadas exibidas são as do centro da vista, não uma medição GPS.

O fundo raster usa uma transformação por faixas de Web Mercator para a projeção geográfica de referência do visor. Geometrias originais, consultas e estatísticas não foram alteradas. A camada municipal mantém seus contornos, sem preenchimento opaco sobre OSM. A vista pode mostrar contexto além da fronteira estadual; os dados temáticos continuam exclusivos de MS.

© OpenStreetMap contributors. https://www.openstreetmap.org/copyright

Política: https://operations.osmfoundation.org/policies/tiles/ — apenas navegação interativa, cache HTTP normal, sem pré-download nem pacotes offline. A disponibilidade do servidor não é garantida. Os blocos requisitados revelam aproximadamente a área visualizada ao provedor; os registros de campo não são enviados. Não se inclui o fundo OSM nos relatórios ou pacotes offline. Para uso extensivo, avaliar serviço próprio ou contratado, com permissão explícita de uso offline quando necessário.

A integração e alinhamento serão testados com blocos sintéticos; acesso real deve ser validado no navegador do usuário.
