# IVY CAR v0.6.5 — consulta independente das camadas CAR

Consulta federal por extensão e tema selecionado, sem bloqueio geral acima de 15 imóveis. Filtro espacial WFS com prefixo CAR de MS e BBOX; até 500 feições por tema, 200 perímetros e 8 MiB por resposta. Caso o serviço rejeite expressamente o filtro direto, usa lotes de até 15 códigos (máximo 60 lotes alternativos por operação). Memória de feições limitada a 24 MiB por consulta federal; pacote offline continua limitado a 20 MiB. Resultados parciais, limites, erros e respostas vazias são identificados. A consulta manual avançada continua limitada a 15 códigos. A atualização automática continua opcional. Não há download integral do CAR. A aceitação do novo filtro pelo SICAR e CORS da fonte temática ainda exigem teste real; testes simulados não comprovam conectividade. Dados, guia didático e caderno mantidos.

# IVY CAR v0.6.4 — arquitetura tecnológica e autonomia digital

Ajuda → Arquitetura tecnológica, autonomia digital e soberania dos dados: hospedagem estática, processamento no dispositivo, fluxo de dados, consulta seletiva aos serviços oficiais, armazenamento local e limites. Inclui exercício de verificação online/offline e instalação por dispositivo. Capítulo imprimível: `docs/arquitetura_tecnologica.html`. Mantidos os dados, conectores e guia didático; sem alteração de geometria, perfis, itinerários ou formato do caderno. Não há comprovação nova de redução de carga no SICAR.

# IVY CAR v0.6.3 — guia didático

Ajuda → Guia de utilização das camadas: 113 fichas individuais (50 camadas locais, 51 tipos federais, 12 serviços remotos), com aplicação, exercício, combinações e limites. Ajuda → Atividades de aprendizagem: sete roteiros com objetivos, procedimentos, entrega e critérios de avaliação, além de glossário. Guia imprimível: `docs/guia_didatico.html`. Os dados cartográficos, os conectores, os perfis e os itinerários não foram alterados. As consultas reais e o uso offline em dispositivos físicos continuam sujeitos à validação. Não há certificação ambiental.

# IVY CAR v0.6.2 — APP e consulta seletiva

APP declaradas e APP a recompor em grupos próprios, seleção individual ou por grupo, estado por tema, cores distintas e perímetros mais transparentes. Atualização automática opcional, desligada inicialmente. Limites de 15 imóveis por consulta temática e 500 feições por tema preservados. Dados oficiais em tempo real dependem de rede, TLS e CORS; nenhuma garantia de ausência de APP em resposta vazia. As 50 camadas territoriais, 3.877 poços e 960 silos permanecem inalterados. GitHub Pages: publique os arquivos na raiz, sem GeoPackages completos.

# IVY CAR v0.6.1 — base territorial local e CAR sob demanda

**Escopo: exclusivamente Mato Grosso do Sul.** A base distribuída contém 50 camadas e 47.819 registros geográficos, inclusive 3.877 poços SIAGAS e 960 silos CONAB/WRI (compilação 23/07/2026, arquivo modificado 20/08/2026). Não é necessário obter os silos novamente. Os dados de corte, fontes, limitações e links de atualização são apresentados na Ajuda. Os GeoPackages completos do SICAR não integram o pacote nem devem entrar no Git. A consulta por área visível do SICAR federal e do CAR-MS estadual usa fontes independentes. A atualização após zoom é ativada na tela da fonte; pode ser desligada. Apenas a última fonte aberta é atualizada automaticamente. Limites: 0,65° por eixo, 200 imóveis federais por vista, 15 imóveis para temas ambientais, 500 feições por tema/camada. Consultas parciais e falhas são identificadas; não constituem certificação ambiental.

**Instalação:** executar `python scripts/servir.py`; porta preferencial 18769. A versão publicada em HTTPS oferece `Camadas → Base territorial offline` para copiar os arquivos não CAR para armazenamento do navegador; o modo CAR permite guardar a última consulta de cada fonte separadamente. O modo local Python já usa os arquivos do disco. OSM não integra o pacote offline. Os serviços federais e estaduais continuam sujeitos a disponibilidade, TLS e CORS; a consulta real e o offline físico ainda requerem validação.

**Pendências de aquisição:** MapBiomas Coleção 11 (cobertura 2025), ANA BHO6 e irrigação, IMASUL outorgas, IBGE PAM/PPM/PEVS e agricultura familiar, áreas urbanizadas, SIGEF e CNES completo. As camadas de vegetação histórica, SIGA parcial e recursos hídricos SGB não são substitutos dessas fontes. Os dados externos não puderam ser baixados neste ambiente. Links oficiais na Ajuda. O pacote não afirma que todas as bases desejadas estejam disponíveis. Nenhum cálculo hexagonal foi refeito.

## Histórico e documentação das versões anteriores

# IVY CAR · v0.6.0

**Plataforma Aberta de Inteligência Territorial Rural**

Protótipo de desenvolvimento · piloto Mato Grosso do Sul · 27/11/2026.

Autores: Carlos Busón Buesa, Carlos Otávio Zamberlan e Moisés Centenaro.

## Como abrir

Extraia o ZIP inteiro. No Windows, execute `INICIAR_WINDOWS.bat` (Python 3.8 ou superior). O servidor próprio de IVY CAR abre `http://127.0.0.1:18768/index.html` se a porta estiver disponível; caso contrário usa uma porta livre escolhida pelo sistema, exibida no terminal. Não reutiliza o endereço de outro aplicativo. Para abrir sem lançar o navegador, execute `python scripts/servir.py --no-browser` e copie o endereço mostrado. Não abra `index.html` diretamente como arquivo; o carregamento por fetch e a instalação PWA exigem HTTP local ou HTTPS. O servidor só escuta na interface de loopback.

A PWA pode ser hospedada como site estático HTTPS após revisão das licenças das fontes. O primeiro carregamento requer acesso aos arquivos da distribuição. A interface essencial é armazenada no cache; outras camadas são carregadas separadamente quando consultadas. O navegador pode limitar ou apagar esse cache.

## Escopo real

- Visor vetorial independente, com pan, zoom, pinça, geolocalização mediante permissão, seleção de feições e hexágonos.
- 30 camadas locais selecionadas, 27.791 registros, incluindo a malha de 1.554 células, extraídos de uma distribuição histórica de JOAJU MS. Geometrias para visualização simplificadas e atributos públicos selecionados.
- Perfis descritivos pré-calculados com geometrias originais: áreas efetivas, áreas de interseção com unidades de conservação, assentamentos e territórios tradicionais, pontos e extensão aproximada de rodovias.
- Consulta por atributos, filtro por envelope da vista, exportação CSV/GeoJSON, legendas e controle de transparência, 33 traçados de estudo.
- Importação voluntária de GeoJSON para teste local de visualização, sem integração SICAR.

**Não é ainda uma solução completa do desafio 3 de InovaCAR.** O pacote original não contém as bases oficiais do CAR, e a API, filtragem antes da transferência de dados CAR, atualização e testes de desempenho ainda não foram implementados. A importação local não equivale a acesso oficial. Não se apresentam indicadores de desempenho não medidos. O aplicativo não atesta propriedade ou regularidade ambiental.

## Decisões técnicas

O layout (cabeçalho, mapa central, catálogo, ficha, navegação inferior) e as camadas foram derivados do atlas anterior. O HTML monolítico e os oito índices anteriores não foram transportados; o visor compacto em Canvas é uma implementação nova, sem dependências externas, com projeção equiretangular regional para visualização. Esta decisão reduz dependência de CDN, mas ainda não substitui um motor SIG de precisão ou um mapa base de ruas/satélite. O filtro por vista usa envelopes; a exportação GeoJSON contém a geometria simplificada, não os dados oficiais integrais.

Os arquivos originais não foram alterados. Os arquivos `docs/origem.txt` e `docs/inventario_migracao.json` registram a proveniência. A biblioteca de dados está sujeita à confirmação de licenças e atualidade antes da publicação; a distribuição atual destina-se a desenvolvimento e avaliação pelo próprio grupo de pesquisa. Nenhuma alegação de endosso institucional.

Consulte `docs/README.md` para método e limites, `docs/bibliografia.md` para referências selecionadas, e `CITATION.cff` para autoria. 

## v0.2.0 — consolidação de camadas

33 camadas locais, 36.242 feições; 11 serviços oficiais documentados para consulta experimental. Acrescentadas geologia regional, hidrogeologia regional e vegetação original RADAM. Não correspondem à cobertura atual do solo. Rotas preservadas, sem mudanças nesta etapa. Estatísticas hexagonais antigas permanecem inalteradas.

Acesso online: CAR > Consultar CAR-MS online, ou Camadas > Fontes oficiais online. Aproximar mapa para extensão inferior a 0,65° em cada eixo; consulta de total antes da transferência, máximo 500 feições. Lista positiva de atributos, sem solicitar nomes de proprietários ou documentos. Dados temporários, não cacheados pelo service worker. Requisições diretas ao PIN MS, dependentes de rede, CORS e disponibilidade. Não foi possível validar a rede externa neste ambiente. Não publicar como integração concluída.

Pendências: silos CONAB, MapBiomas uso/cobertura atual, pivôs ANA, bacias, poços SIAGAS, infiltração PIH-MS, áreas urbanizadas IBGE, SIGEF, CNES completo, estatísticas PAM/PPM/PEVS/Censo Agropecuário, revisão de licenças. O arquivo docs/camadas_pendentes.md documenta a próxima aquisição. Não há geometria simulada nem zeros imputados.

## v0.3.0 — aquisição de bases, sem novos cálculos

41 camadas locais, 38.016 feições. Oito novas camadas históricas extraídas do ZIP de referência e recortadas à união dos limites municipais originais. As capturas SIGA MS e CNES são parciais. Aeródromos, concessões e unidades federais não são inventários completos. O risco de fogo não é atual. Postos ANP são agregados municipais representados por ponto. Os perfis e itinerários anteriores permanecem byte a byte inalterados. A cobertura exata das 33 camadas herdadas ainda deve ser auditada.

O plano de aquisição `docs/plano_aquisicao_v030.csv` distingue SICAR federal (somente MS), CAR-MS estadual e demais fontes. A consulta federal ao GeoServer falhou neste ambiente e o acesso direto externo por DNS também falhou. Nenhuma base CAR oficial baixada. Não confundir catálogo de fontes com dados locais. A auditoria de licenças, atualização e instalação real PWA permanece pendente.

## v0.4.0 — preparação da aquisição CAR

Nenhuma camada oficial CAR foi baixada: falha DNS no ambiente e acesso ao portal de downloads não confirmado. O catálogo local continua com 41 camadas. A rotina `scripts/importar_car.py` recebe um arquivo oficial obtido pelo operador, distingue fonte e tema, reprojeta, recorta ao limite de MS disponível, seleciona atributos por lista positiva e grava proveniência e hashes. Não deduplica automaticamente registros nem verifica licença ou completude. Os cálculos e rotas foram preservados. Consulte `docs/aquisicao_car_v040.md`.

## v0.4.1 — SICAR federal seletivo e malha inicialmente desativada

Abra pelo servidor próprio: `python scripts/servir.py --no-browser` (não `python -m http.server`, que não oferece a rota local SICAR). A malha continua disponível, mas não é carregada no mapa inicial. CAR > Consultar SICAR / CAR-MS online > Federal — SICAR · imóveis rurais (MS). Aproxime o mapa e consulte a área visível. A fonte federal usa exclusivamente `sicar:sicar_imoveis_ms`, filtro UF=MS, contagem anterior à consulta e máximo de 500 feições. O servidor Python local faz a consulta HTTPS com validação TLS; o site estático usa WFS direto, condicionado ao CORS. Campos públicos em lista positiva; dados temporários sem cache de API. O serviço estadual permanece separado. Não foram obtidos arquivos CAR oficiais nesta versão. Temas federais ambientais continuam pendentes de download oficial. As 41 camadas locais, perfis e rotas permanecem inalterados.

Referências técnicas: https://consulta.car.gov.br/ ; https://www.gov.br/car/pt-br/assuntos/o-que-e-o-sicar/sicar-nos-estados ; https://github.com/leandromet/camposcope/blob/main/doc/05-sicar-geoserver.md (documentação independente do WFS, esquema ainda não validado ao vivo neste ambiente).

## v0.4.2 — aquisição local de poços e silos

Execute `BAIXAR_AGUA_LOGISTICA.bat` para baixar a base SIAGAS de MS a partir de revisão fixa do PIH MS, ou importar uma exportação CSV pública de armazéns SICARM/CONAB. O mapa incorpora apenas arquivos processados com registros válidos, usando um catálogo local separado. Não foram embarcadas novas geometrias neste pacote; o total de referência continua em 41 camadas. A atualização conserva o SICAR federal/estadual, a malha desligada, as estatísticas históricas e os itinerários. Consulte [aquisição local](docs/aquisicao_agua_logistica_v042.md). Os dados locais e arquivos brutos ficam fora do versionamento até auditoria de licenças.

## v0.4.3 — distribuição integral e inicialização local

Este ZIP reúne a base de 41 camadas e as atualizações 0.4.1 e 0.4.2. Não é necessário aplicar patches anteriores. Feche servidores antigos, extraia em uma pasta nova para testar e execute `INICIAR_WINDOWS.bat`. A porta preferencial agora é 18766 para evitar cache e conflito com versões anteriores. A janela do servidor informa a versão, pasta e URL real. Se a porta estiver ocupada, use a URL efetivamente exibida. Em localhost, as respostas HTTP não são armazenadas pelo cache HTTP e o service worker prefere a rede, com fallback offline. A malha continua desativada ao abrir. A aquisição de poços e silos permanece local e depende da execução de `BAIXAR_AGUA_LOGISTICA.bat`. As bases CAR completas permanecem pendentes. Não foram recalculados perfis nem alterados itinerários.

## v0.4.4 — cartografia temática
Restaurados os campos de classificação e as cores registradas do SGB para hidrogeologia e geologia. A legenda é gerada a partir das classes presentes. Duas classes cársticas não tinham cor no registro de simbologia recuperado; as cores provisórias são explicitamente assinaladas. O recorte hidrogeológico de visualização foi limitado à união dos municípios locais (204 feições de 391 originais). O Guarani aparece como contorno tracejado, sem ocultar as classes. Não há alteração de perfis hexagonais nem itinerários. A fonte hidrogeológica é o serviço Atlas Hidrogeológico, não a reprodução certificada da carta estadual de 2024.

## v0.4.4 — aquisição pela interface
Em **CAR**, dois painéis independentes: SICAR federal (MS) e CAR-MS estadual. Cada painel contém sua consulta seletiva e acesso à fonte de aquisição oficial; não há download integral automático do CAR. Em **Camadas → Baixar poços / importar silos**, o servidor Python local oferece aquisição de poços (básica ou fichas complementares) e importação de CSV público SICARM selecionado pelo usuário. O catálogo é atualizado após conclusão e a camada pode ser exibida com um botão. Os itens pendentes também aparecem nos grupos Água e Logística. O servidor deve ser iniciado por `python scripts/servir.py`, porta preferencial 18767; não usar `http.server`. Nenhuma base de poços ou silos foi incluída no ZIP: a rede externa está indisponível no ambiente de preparação. Os dados locais já existentes são preservados ao extrair sobre a pasta anterior. A aquisição via navegador depende do servidor Python local e não está disponível em hospedagem estática.

Validação: 9 testes unitários herdados passaram; sintaxe JavaScript e Python verificadas; contagens e correspondência de classes verificadas nos 41 arquivos; perfis e rotas idênticos ao ZIP 0.4.3; API local de estado, rejeição de ação inválida e bloqueio de origem externa verificados por HTTP. Navegação automatizada Chromium bloqueada por política do ambiente. Teste real de download, renderização no navegador do usuário e instalação PWA pendentes.

## v0.4.5 — dados PIH MS e qualidade cartográfica

49 camadas locais, 46.860 feições/registros no catálogo. Poços SIAGAS: 3.877 pontos já no pacote (snapshot 14/08/2026; fichas extraídas de PIH MS). Abra Camadas → Água → Poços cadastrados. Não precisa baixar novamente. Os silos seguem pendentes de CSV oficial CONAB.

Camadas hidroestratigráfica e geológica substituídas por cópias do pacote PIH MS; domínios, contatos, infiltração, geomorfologia, bacias, cursos e massas de água integrados. Cores e padrão cárstico oficiais recuperados do renderer SGB para hidroestratigrafia/domínios; geologia com renderer oficial 2006. Para infiltração, geomorfologia e bacias, paletas da implementação de referência PIH MS, sem confirmação da equivalência oficial. Demais classes com cores de identificação claramente marcadas quando não oficiais. Solos (230 classes) e RADAM (56 classes): execute ATUALIZAR_SIMBOLOGIA.bat no Windows para tentar obter o renderer oficial PIN MS; se faltar qualquer classe, mantém a simbologia provisória. A legenda e o mapa usam a mesma classificação.

Cada ficha de camada contém descrição, fonte, data/versão, escala quando conhecida, limitações, legenda e link de origem. Consulte docs/auditoria_extracao_pih_v045.json. Os arquivos do PIH MS são fontes de dados, não código incorporado; créditos Carlos Busón Buesa e Sandra Garcia Gabas. Condições das fontes originais preservadas; revisão de direitos de redistribuição antes de publicar no GitHub. Não recalculamos os hexágonos; geometrias de itinerários intactas (classificação visual apenas).

## v0.4.6 — Caderno de Campo

Aba Campo: registros pessoais por estação/projeto, observações, GPS opcional, coordenadas manuais, fotografia com faixa de identificação, bússola e clinômetro experimentais via APIs do navegador, mapa pessoal e exportação JSON/CSV/GeoJSON/ZIP. Importação JSON IVY CAR cria novas cópias. Sem envio de registros a servidores. Não há gravação de percurso, áudio ou vídeo, integração automática com CAR, nem cálculo novo de hexágonos. Não é equivalente ao APK ITA MAÑA: sensores nativos não foram portados. Consulte `docs/caderno_campo.md`.

Mantenha o endereço `http://127.0.0.1:18768/index.html`: IndexedDB depende da origem e do perfil do navegador. Exporte antes de mudar de endereço, apagar dados ou desinstalar.

## v0.4.7 — Ajuda, autoria e bibliografia

Dez seções da ajuda em português, acessíveis por ?, ⓘ e Mais. Inclui referências documentais selecionadas, as 49 fontes locais e os 12 serviços remotos, separados por estado de aquisição; catálogo pesquisável e cópia HTML/Markdown/CSV. O IVY CAR é desenvolvido no âmbito do projeto de pós-doutorado. A UEMS e o PPGDRS autorizaram o uso de seus logotipos neste projeto. Os perfis biográficos foram recuperados do pacote JOAJU MS e sua autorização de publicação deve ser verificada separadamente. Metadados bibliográficos e licenças externas ainda sujeitos a revisão. Nenhuma alteração nas geometrias, perfis, itinerários, armazenamento do caderno ou porta 18768.


## v0.4.8 — SICAR federal e poços locais

Abra **INICIAR_WINDOWS.bat** ou `python scripts/servir.py --no-browser` (porta preferencial 18768). NÃO use `python -m http.server`: ele não fornece a API. Na aba Camadas, use **Mostrar 3.877 poços no mapa**. Os poços SIAGAS e atributos básicos já estão em `data/pocos_siagas_ms.geojson`. Não é necessário baixar novamente. Silos: arquivo CONAB/SICARM ainda não obtido; o importador CSV permanece disponível.

Em CAR > SICAR federal, nove temas são listados, com estado real de importação. O WFS online continua limitado aos perímetros. Para os demais temas (ou perímetros offline no computador), obtenha os ZIPs do portal oficial https://consulta.car.gov.br/ para MS, execute `IMPORTAR_SICAR_MS.bat`, selecione os ZIPs e aguarde o relatório. O importador instala dependências somente com confirmação, preserva os originais, filtra atributos públicos, recorta ao limite de referência de MS e cria um banco SQLite/RTree separado para cada tema. A página consulta o banco local por envelope, até 500 feições e 16 MiB por consulta. Não é download offline no telefone. Bases ainda não adquiridas aparecem como pendentes, nunca como zero feições. A consulta estadual permanece independente. Nenhuma base oficial CAR completa foi incluída no ZIP.

Referências para os nove temas: https://www.gov.br/governodigital/pt-br/infraestrutura-nacional-de-dados/territoriais/bases-e-sistemas/sicar/sicar-sistema-nacional-de-cadastro-ambiental-rural/ e https://basedosdados.org/dataset/6b687e32-32bb-4dd6-ac8b-7dfa011ac619 . O esquema dos ZIPs reais atuais ainda precisa de validação.


## v0.4.9 — aquisição direta dos silos

Em Camadas > Água e logística, selecione **Baixar silos de MS (CONAB/WRI)** ou execute `BAIXAR_SILOS_MS.bat` diretamente no Windows. A operação baixa o GeoParquet público BR_intake_points (1.355.041 bytes; 18.802 linhas brasileiras), verifica SHA-256, filtra UF MS e valida as coordenadas no limite municipal de referência. O arquivo nacional é temporário; somente os pontos de MS e seus atributos técnicos são guardados. A fonte intermediária é World Resources Institute, *Soft Commodity Infrastructure (Brazil)*, compilação de 23/07/2026, arquivo modificado em 20/08/2026, CC BY 4.0 declarada pelo catálogo; origem CONAB. Não é uma consulta em tempo real ao SICARM. Não contém nomes de operadores, CPF/CNPJ, telefone ou endereço. A primeira execução pode instalar PyArrow e dependências em pasta local separada, com consentimento explícito. O CSV oficial continua como alternativa. O download binário real não pôde ser realizado no ambiente de desenvolvimento; o arquivo não está embutido. Ver documentação e SHA em docs/silos_wri.md.

## v0.5.1 — Consulta seletiva federal

CAR → SICAR federal → Consulta online: perímetros e 51 temas. Consulta por área (200 imóveis no máximo) ou por até 15 códigos de MS. Marque imóveis e temas. O aplicativo consulta um tema por vez e diferencia resposta vazia de erro. Cada resposta é limitada a 8 MiB e cada tema a 500 feições. A lista de tipos vem do catálogo do Consulta SICAR 1.0.1 (Vinicius Cruvinel Rego, GPL-2.0-or-later), usado como referência do protocolo WFS; cliente implementado separadamente, sem dependências QGIS. Cores de identificação próprias, não legenda oficial. O catálogo não garante a existência de feições em MS nem a disponibilidade atual dos serviços.

Use `python scripts/servir.py` (porta preferencial 18769). O relay local é somente leitura, restrito a serviços e tipos definidos; no GitHub Pages o cliente tenta acesso direto, dependente de CORS. DNS/rede indisponíveis no ambiente de desenvolvimento: **consultas reais e CORS ainda não validados**. O armazenamento IndexedDB guarda um pacote de até 20 MiB, substituindo o anterior; recuperação offline depende do navegador/origem. Limpar dados do navegador pode apagá-lo. Não representa cadastro integral, regularidade ambiental ou análise oficial.

Referência: Rego, V. C. (s.d.). *Consulta SICAR* (versão 1.0.1) [Complemento QGIS]. https://plugins.qgis.org/plugins/sicar_consulta/ . Serviços: https://geoserver.car.gov.br/geoserver/sicar/ows e https://consulta.car.gov.br/geoserver/ows.

49 camadas locais e perfis anteriores preservados; nenhuma base federal integral ou silos novos incluídos.

## v0.5.2 — Nota fundamental na Ajuda

Abertura da Ajuda e seção CAR apresentam a consulta seletiva, o crédito ao Consulta SICAR 1.0.1, os serviços federais, limites e instruções de uso offline. Corrigido endereço preferencial (18769). Mantida a mesma origem do navegador e o cache de camadas da v0.5.1. Nenhuma alteração às bases cartográficas, consultas ou cálculos. Validação real dos serviços, CORS e IndexedDB continua pendente.

## v0.5.3 — Caderno de Campo e Observação Territorial

Fichas temáticas opcionais, vínculo manual a feições, contexto poligonal com fontes/precisão, área local seletiva (20 MiB), percurso GPS em primeiro plano com salvamento progressivo, fotografia com metadados e original opcional, relatório HTML A4 para impressão/PDF e GPX. Não modifica os registros oficiais; os dados pessoais permanecem locais. Mantida a porta 18769 e as bases cartográficas. A área offline guarda somente feições carregadas, sem recorte; o acesso offline à interface depende da instalação/cache HTTPS. Consulte `docs/caderno_campo.md`.

## v0.5.4 — seleção federal por lista
Consultar área visível preenche lista aberta (até 200 imóveis). Filtro por código/município, marcação manual até 15 e botão Baixar selecionados; temas opcionais. Apenas os perímetros e resultados temáticos dos selecionados entram no pacote offline e no GeoJSON. Alterar a seleção exige novo download. Mesma porta 18769, dados locais e caderno preservados.

## v0.5.5 — catálogo federal visível
Os 51 temas aparecem antes da lista de imóveis, com busca e grupos abertos. Selecione a sede municipal para aproximar o mapa, ajuste a área rural e clique em Consultar área visível. A lista de imóveis depende de resposta válida do SICAR; não é necessário informar códigos manualmente. Não consulte o estado inteiro. Mensagens da localização ficam separadas das mensagens de download. Teste real dos serviços ainda pendente.

## v0.5.6 — consulta direta das camadas federais
Selecione os temas e pressione **Consultar camadas da área visível**. O sistema pesquisa primeiro os perímetros no WFS. Até 15 códigos encontrados: consulta os temas para todos; acima disso, mostra a lista para escolha de até 15. O botão inferior também inicia a pesquisa quando a lista ainda está vazia. Nenhum código manual obrigatório. A API local informa versão e falhas de rede/HTTP; a disponibilidade real do serviço não foi confirmada neste ambiente. Use `python scripts/servir.py` e o endereço mostrado no terminal.

## v0.5.7 — fundo de mapa e referências geográficas

Seletor de fundo local, OSM Carto padrão e OSM Carto em cinza (mesma fonte). Grade adaptativa WGS 84 e coordenadas do centro. A malha hexagonal continua desligada. OSM só é solicitado após seleção do usuário; sem prefetch, sem inclusão nos pacotes offline. Ver `docs/mapas_referencia.md`. Porta 18769 e bases anteriores preservadas.

## v0.5.8 — correção experimental de negociação HTTPS
A captura de teste no Windows mostrou `SSLV3_ALERT_HANDSHAKE_FAILURE` na consulta federal. O servidor local tenta Python/OpenSSL e, apenas em erro TLS, o curl.exe do Windows com validação de certificados; se necessário, tenta TLS 1.2. Não há desativação de certificados, HTTP inseguro ou redirecionamentos. Se persistir, execute `DIAGNOSTICO_SICAR.bat`. A disponibilidade remota não foi comprovada neste ambiente. Nenhuma camada, rota, dado pessoal ou perfil foi alterado.

## v0.5.9 — legibilidade cartográfica
Contatos hidroestratigráficos SGB 2024: 1.116 contatos aflorantes em linha contínua discreta e 7 contatos interpretados em linha tracejada. Traços finos em escala regional, mais visíveis com zoom; legenda linear correspondente. Estilo de visualização IVY CAR, não legenda oficial verificada. Fonte regional 1:1.000.000. Rótulos municipais com halo e supressão de colisões. Nenhum arquivo de dados alterado. Correção TLS experimental de v0.5.8 preservada.

## v0.6.0 — rotas individuais e datas de corte
32 percursos selecionáveis, um de cada vez: 31 reconstruídos na rede rodoviária histórica disponível, mais a Bioceânica preservada. Caminho para os Ervais permanece pendente porque há ponto fora da tolerância de 3 km do componente conectado. Não são rotas de navegação; continuidade física, permissões e condições atuais não foram verificadas. O original esquemático foi arquivado em docs. Ajuda > Datas de corte e atualização das bases mostra metadados por camada e caminhos opcionais para atualizar. Preserve data/local e data/camadas_locais.json ao extrair esta versão sobre a instalação existente: não há necessidade de baixar silos novamente se já importados. O importador SICAR aceita GPKG e ZIP de um tema. Nenhuma nova base externa foi baixada.

### Publicação HTTPS com consulta federal

Este pacote acrescenta um servidor público de leitura, separado do servidor
local e das rotas de aquisição. Publique o Dockerfile em um serviço de
contêineres HTTPS, na raiz do domínio, com acesso de saída aos GeoServer do
SICAR. O serviço atende a interface e `GET /api/sicar-wfs` na mesma origem.
A interface ativa essa rota automaticamente quando aberta nesse servidor.
O mapa federal conserva a fonte dos perímetros e consulta os temas no GeoServer
da Consulta Pública. Os arquivos estaduais de GeoPackage ficam fora do pacote.

Para testar o contêiner localmente, execute `docker build -t ivy-car-publico .`
e `docker run --rm -p 8080:8080 ivy-car-publico`. Abra
`http://127.0.0.1:8080/` e consulte a área visível no menu CAR federal.
A API aceita apenas operações de leitura previamente validadas no gateway.

## Medição das consultas CAR

Em **CAR → área visível → Medição da consulta**, exporte o JSON gerado pela última consulta federal ou estadual da sessão. O arquivo registra área, temas, duração, tentativas de requisição no navegador, bytes do corpo lido e resultado por camada. Respostas incompletas ou com tamanho desconhecido são sinalizadas. Os bytes são medidos após a descompressão e não representam tráfego de rede. O indicador HIT do relay registra reaproveitamento de uma resposta; MISS indica uma consulta que não foi atendida pelo cache. Chamadas internas, carga do SICAR e comparação com arquivos integrais exigem medições próprias. Nenhum resultado de teste é incluído por padrão.

### Pontos de revisão do protótipo

- Executar séries repetidas em recortes comparáveis e manter testes automatizados de comportamento e limites, além da verificação em produção.
- Medir a disponibilidade e o arranque após inatividade no plano gratuito do Render. Avaliar hospedagem contínua para operação institucional.
- Medir o efeito do cache experimental de 60 segundos para respostas WFS públicas, completas e não vazias. O diagnóstico indica HIT ou MISS quando a resposta passa pelo relay. Verificar atributos suportados pela fonte para filtros adicionais.
- Conferir direitos de redistribuição por camada e a proveniência do catálogo de temas. A licença MIT do código é independente dessas permissões.
- Documentar parâmetros necessários para replicar o piloto em outras UFs e identificar a versão enviada por tag após a revisão.
