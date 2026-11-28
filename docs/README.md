# Notas técnicas — versão 0.1.0

## Migração e escopo

A versão inicial usa o pacote JOAJU MS v1.8.0-dev (build 14/09/2026) como fonte de dados e referência de organização da interface. O visor foi reestruturado em HTML, CSS, JavaScript e Canvas, sem serviços externos obrigatórios. Os arquivos originais e os avisos de licença são preservados na documentação de origem; os índices turísticos, patrimoniais e geocientíficos, a marca original, referências não pertinentes e os menus de pesquisa anteriores não foram transplantados. Não inclui código AGPL de PIH-MS, PAG ETR, ITA MAÑA ou COSTA VIVA.

## Geometrias e cálculos

A visualização usa geometrias simplificadas (tolerância de 0,00018 grau, preservação topológica por feição, coordenadas arredondadas a seis decimais). Isso não garante a topologia compartilhada entre polígonos adjacentes. Os atributos foram selecionados; a feição de origem integral continua disponível no ZIP de origem. Não utilizar o GeoJSON visual para delimitação legal ou cálculo de áreas de precisão. As cores são temáticas, não simbologia oficial das classes. O visor usa projeção equiretangular regional, não um sistema de navegação.

Os perfis foram calculados a partir das geometrias originais, não das simplificadas, em projeção Lambert azimutal equivalente centrada em 20,5° S, 54,5° W, WGS84. Geometrias inválidas são tratadas com `make_valid`. A área efetiva é a área do hexágono recortado pela malha estadual de origem. As áreas de cada grupo de polígonos são calculadas pela união das interseções com a célula, evitando contagem repetida dentro do mesmo tema. As classes entre temas podem se sobrepor. Contagens pontuais usam interseção; em fronteira comum o menor identificador lexicográfico de célula é selecionado. As extensões de rodovias são aproximações planas na projeção utilizada. Zero representa ausência no snapshot consultado, não ausência no território. Não há índice composto ou inferência de aptidão rural. PIB e população permanecem municipais.

## Reprodutibilidade

Os scripts `scripts/migrar_camadas.py` e `scripts/calcular_perfis.py` exigem Python 3, Shapely 2 e pyproj e o ZIP de origem (com raiz atlas-interativo-ms-main). Execute os dois, nessa ordem, passando o caminho do ZIP. O catálogo, inventário e dados gerados substituem a versão local, não o ZIP de entrada.

## Camadas excluídas ou pendentes

- SICAR: não consta da distribuição de origem; integração, autorização e validação da fonte pendentes.
- SIGA-MS safras 2023–2024: 1.510 feições existem no pacote original, mas o catálogo informa autenticação do serviço. Não redistribuídas sem verificar direitos e cobertura.
- CNUC recorte federal: apenas 8 feições no snapshot original. Mantido fora para não confundir a cobertura com inventário completo; mosaico estadual permanece identificado.
- CNES: apenas 20 pontos no snapshot original; excluído até captura adequada.
- Hidrografia e geomorfologia: arquivos vetoriais integrais não distribuídos no ZIP GitHub. Pendentes de fonte.
- Mapa hidrogeológico antigo: 391 polígonos no atlas de origem. Não adotado para permitir uso do produto estadual 2024 auditado em PIH-MS. Poços SIAGAS e infiltração ainda não importados.
- Silos/CONAB, áreas urbanizadas oficiais IBGE, MapBiomas, dados produtivos municipais, processos minerários e caderno de campo: candidatos pendentes, não presentes como funcionalidades completas nesta versão.

## Licenças, privacidade e uso

Código novo com intenção de distribuição MIT; preservar avisos do código e conteúdo reaproveitado. A licença do código não se estende a dados de terceiros. Os termos específicos de redistribuição não foram verificados nesta migração. Verifique cada fonte antes de publicar e mantenha créditos. O importador lê arquivos do usuário localmente e não envia dados; tenta excluir alguns campos pessoais evidentes, mas não garante anonimização de arquivos. Não importe dados pessoais nem dados comunitários restritos. Geolocalização só é solicitada pelo botão e fica na memória da sessão. Não existe backend, autenticação, telemetria ou conta de usuário.
