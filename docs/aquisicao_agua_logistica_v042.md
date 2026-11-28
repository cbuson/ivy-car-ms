# IVY CAR 0.4.2 — aquisição local: poços e armazéns

Escopo: somente Mato Grosso do Sul. A malha permanece desligada ao iniciar. Nenhum cálculo hexagonal ou itinerário foi alterado. As 41 camadas de referência permanecem disponíveis; as duas novas camadas entram no catálogo apenas após aquisição/importação válida.

## Windows

1. Extraia a atualização na raiz de `ivy-car`, após guardar uma cópia da versão anterior. Aceite a substituição dos arquivos de código. Não é necessário substituir os dados existentes.
2. Execute `BAIXAR_AGUA_LOGISTICA.bat`. Opção 1: poços com atributos complementares. Opção 2: apenas cadastro básico, útil para conexão lenta. Não execute simultaneamente duas instâncias do importador.
3. O arquivo canônico tem 3.877 linhas de dados. A revisão PIH MS está fixada e o hash Git é conferido. Até 64 arquivos de fichas técnicas (aproximadamente 48 MB antes de compactação) são obtidos opcionalmente; se a rede falhar, ficam campos nulos. Os arquivos originais e relatórios permanecem em `../IVY-CAR-DADOS/agua_logistica/`, fora da raiz HTTP e do Git. O catálogo local informa o número efetivamente aceito. A filtragem usa os limites municipais simplificados existentes; possíveis exclusões de borda devem ser auditadas antes de uso científico.
4. Para armazéns, opção 3 abre o serviço oficial CONAB. Selecione MS e obtenha a exportação pública tabular com CDA, latitude e longitude, preferencialmente CSV. Se apenas XLS/XLSX estiver disponível, salve como CSV UTF-8 no Excel sem modificar as coordenadas; confira os códigos e unidades. Não use a tabela municipal agregada como se fossem pontos individuais. O portal pode exigir interação manual, e a disponibilidade da exportação ainda não foi confirmada. Opção 4 abre a seleção de arquivo e importa o CSV obtido. Se o cabeçalho não for reconhecido, o terminal informa as colunas; é possível usar `python scripts/adquirir_agua_logistica.py silos "arquivo.csv" --coluna "latitude=NOME_EXATO" --coluna "longitude=NOME_EXATO" --coluna "cda=NOME_EXATO"`. Coordenadas devem estar em graus decimais WGS84; DMS não é convertido automaticamente. Capacidade em toneladas só quando a unidade está indicada; preserve e audite unidades e separadores numéricos de origem.
5. Inicie o servidor com `python scripts/servir.py --no-browser`. Abra a URL impressa. Se o servidor já estiver rodando, recarregue o navegador com Ctrl+F5. Em Camadas > Água ou Logística, ative a camada e toque num ponto para abrir a ficha. Os dados permanecem desligados por padrão.

## Controle de qualidade

A aquisição não transfere código PIH MS. Seleção explícita dos atributos básicos dos registros SIAGAS e fichas técnicas; não inclui proprietário, contato, documentos, índices, avaliações de suficiência ou modelos hidrogeológicos. Valores faltantes permanecem nulos. Vazão estabilizada de ensaio SGB 2024 e capacidade específica são preservadas com indicação da origem, sem inferência de unidade ou disponibilidade hídrica. A situação é a registrada na fonte histórica, não verificação atual de outorga.

A importação SICARM aceita CSV UTF-8 ou Windows-1252 com separador vírgula, ponto e vírgula ou tabulação. Valida UF, CDA e localização dentro do limite de referência. Elimina linhas idênticas; mantém registros distintos com CDA repetido, sem interpretar automaticamente instalações como unidades ou somar capacidade. O arquivo deve vir de uma fonte pública; o importador não comprova sua autenticidade. Apenas atributos autorizados são levados ao catálogo. Não há download automático de silos nesta versão.

O catálogo `data/camadas_locais.json` e as geometrias `data/local/` são ignorados pelo Git até confirmar direitos de redistribuição. O catálogo é atualizado depois de validar e gravar o GeoJSON com nome baseado no SHA-256; relatórios de exclusão e procedência ficam fora do repositório. Não há recálculo de perfis.

## Referências e atribuições

Companhia Nacional de Abastecimento. (s.d.). *Sistema de Cadastro Nacional de Unidades Armazenadoras (Sicarm).* https://www.gov.br/conab/pt-br/atuacao/armazenagem/saiba-mais-sobre-o-cadastro

Serviço Geológico do Brasil. (s.d.). *Sistema de Informações de Águas Subterrâneas (SIAGAS).* https://siagasweb.sgb.gov.br/

Busón Buesa, C., & Garcia Gabas, S. (2026). *PIH MS — Prioridade de Investigação Hidrogeológica de Mato Grosso do Sul* [Repositório, revisão 01377f2abb1feae1e05f63c0cbde7aeb8bcd3ace]. GitHub. https://github.com/cbuson/pih-ms/tree/01377f2abb1feae1e05f63c0cbde7aeb8bcd3ace

Os conteúdos originais PIH MS são CC BY-NC-SA 4.0; os dados de terceiros conservam os termos de origem. A licença MIT do código IVY CAR não se estende aos dados. Validar permissões antes da publicação, inclusive quando houver adaptação de conteúdo PIH MS.
