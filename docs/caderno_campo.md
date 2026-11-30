# Caderno de Campo e Observação Territorial

IVY CAR v0.6.7-campo · Mato Grosso do Sul

## Do cadastro ao campo
Consulte as fontes do CAR, prepare uma área, percorra o território, registre observações e organize um relatório pessoal. O caderno relaciona os dados públicos disponíveis às observações do usuário, sem alterar o CAR oficial e sem produzir certificação ambiental.

## 1. Preparar a visita
No mapa, aproxime a área e ative as camadas necessárias. Para o CAR federal ou estadual, consulte primeiro as feições e temas desejados. Em Campo → Preparar área offline → Guardar área visível, o IVY CAR copia as feições carregadas que intersectam a caixa visível (sem recortar as geometrias). Limite: 0,9° por eixo, 20 MiB e um pacote por origem. Restaurar área recupera cópias datadas, não atualiza o serviço. A interface deve estar disponível em cache numa PWA instalada; em desenvolvimento local, mantenha Python aberto. Verifique o acesso offline antes de sair.

## 2. Observar e documentar
Campo → Nova observação. Use uma estação/projeto para agrupar uma visita, por exemplo nome da propriedade (opcional), data ou código de pesquisa. As fichas de água/poços, APP, reserva legal, solos, agricultura, vegetação, infraestrutura, recuperação, incêndios e biodiversidade têm campos opcionais. Preencha apenas informações efetivamente observadas ou identifique a fonte da informação. Sem GPS, ainda pode salvar notas; também aceita coordenadas manuais WGS84. Uma ficha de qualquer feição do mapa oferece Registrar observação vinculada (vínculo manual, sem atribuir a posição).

## 3. Contexto territorial
Ao salvar uma observação localizada, usa município, solo, unidade hidroestratigráfica e bacia já carregados, mais as camadas poligonais ambientais/CAR pertinentes já ativas, sem iniciar download automático. Guarda classes, identificadores públicos permitidos, fonte, data, escala e relação com a posição. Se o círculo aproximado de precisão GPS alcança uma borda, a interseção é marcada como possível; sem precisão informada, o resultado é explicitamente incerto. A precisão original da cartografia e a simplificação não são medidas pelo GPS. O contexto não se atualiza sozinho ao reabrir; use Atualizar contexto (carregar bases locais) se desejar nova referência ou carregar as bases locais necessárias antes de sair ao campo. Camadas indisponíveis ou não consultadas não comprovam ausência de fenômeno. Não determina regularidade do imóvel, limite legal, infrações, qualidade ou disponibilidade de água.

## Fotografar e medir com o telefone
Abra **Campo → Nova observação → Bússola / clinômetro experimental**. Se quiser registrar a posição de onde observa, obtenha o GPS antes de fotografar. O vínculo com uma feição indica o objeto observado. A posição da ficha indica onde o registro foi feito.

- Toque em **Ativar sensores** e autorize o acesso, se solicitado. Use a borda longa do aparelho para visar sem câmera. Para apontar pela tela, toque em **Ligar câmera** e centralize o alvo na mira. A câmera e os sensores têm controles independentes.
- Use **Guardar leitura** para registrar a elevação e, quando disponível, o azimute. Para comparar direções, use **Fixar A** na referência, **Visar B** no alvo e **Retornar a A** na mesma referência. Mantenha o mesmo modo de visada durante a sequência.
- A ficha mostra as diferenças vertical e horizontal entre A e B e o desvio ao voltar a A. O retorno ajuda a verificar a repetição daquela leitura. A diferença horizontal exige azimutes com a mesma referência. O norte informado pelo navegador não foi verificado.
- Use **Fotografar alvo** ou anexe uma imagem em **Fotografia**. Confira a foto e os valores e toque em **Salvar registro**. O caderno guarda uma fotografia por ficha. Para identificar uma foto ou posição diferente por alvo, use uma ficha para cada alvo.

**Exemplo:** em uma visita a um poço ou a um trecho de margem, registre a posição de observação, fotografe o objeto a partir de um ponto acessível e anote o que foi observado. Use A → B → A em uma prática de comparação angular. As leituras são experimentais e dependem do navegador, do telefone e das condições de uso. A precisão topográfica não foi caracterizada.

Se não aparecer uma leitura recente, ative os sensores novamente e aguarde. Com azimute indisponível, ainda é possível registrar a elevação quando fornecida. Se a câmera traseira não abrir, use a borda do aparelho e anexe a foto pela ficha. Ao recolher a seção ou ocultar a página, os sensores e a câmera são desligados.

A imagem processada registra a hora de processamento e os dados disponíveis da posição. **Guardar também arquivo original** preserva o arquivo selecionado e seus possíveis metadados privados. Coordenadas já impressas só saem da ficha ao remover ou substituir a foto.

## 5. Percurso GPS
Campo → Percurso GPS. Nomeie a estação e inicie explicitamente. O navegador registra pontos dentro de MS com precisão informada de até 100 m, intervalo mínimo de 5 s e filtro de pequenas variações. Pontos aceitos são salvos localmente durante o percurso. Intervalos superiores a 2 min e falhas separam segmentos. Mantenha tela ativa; ocultar a página encerra a gravação. Pare no botão do mapa. Até 3.000 pontos por percurso; não use enquanto dirige. Não é levantamento topográfico. Em Campo → Medir distância, toque em dois pontos do mapa para obter distância aproximada em linha reta. Não mede declividade, distância percorrida ou limite legal; limpe pelo botão do mapa.

## Exportar, compartilhar e restaurar
Em **Campo → Exportar / restaurar cópia**, selecione uma estação para exportar parte do caderno ou deixe o filtro vazio para exportar todos os registros.

- **JSON** Cópia que o caderno restaura como novos registros. Para verificar a cópia, importe o JSON em outro perfil do navegador. Se exportar ZIP, extraia primeiro o arquivo `caderno.json`.

- **ZIP** Reúne JSON, CSV, GeoJSON e GPX. Fotos processadas e originais guardados entram quando a inclusão de dados pessoais está marcada.

- **CSV** Tabela com notas, campos da ficha e leituras. A coluna de fotografia indica se existe imagem na exportação. Use ZIP para obter os arquivos de imagem.

- **GeoJSON e GPX** GeoJSON inclui fichas com posição e segmentos dos percursos. GPX exporta os percursos. Marque a inclusão da localização para exportar esses formatos diretamente.

- **Relatório A4** Gera HTML com as fichas e as medições. Abra no navegador e use Imprimir → Salvar como PDF. A imagem de mapa, se escolhida, é a vista atual no momento da exportação.

Para incluir coordenadas, contexto, vínculos, percursos e fotos, marque a opção correspondente. Sem a marcação, confira também se o texto livre contém dados que prefere manter privados. Se o volume de fotos exceder o limite, exporte por estação. A exportação do caderno preserva as observações, os anexos selecionados e os vínculos disponíveis. Para guardar geometrias de uma camada ou do CAR, use a exportação específica em **Dados**, na ficha da feição ou no painel de consulta avançada do CAR.

## 7. Privacidade e limites
Os registros ficam em IndexedDB no navegador e não são transmitidos ao SICAR. O armazenamento é por endereço e perfil; trocar de porta/domínio ou apagar dados do site pode impedir o acesso. Não há sincronização, login obrigatório ou backend de registros pessoais. GPS, câmera, armazenamento persistente e instalação dependem do dispositivo. O IVY CAR não substitui consulta oficial nem inspeção profissional. Houve uma verificação exploratória dos sensores em um telefone físico. A compatibilidade entre dispositivos e o fluxo offline completo ainda precisam de avaliação.

Referência de desenho dos instrumentos: [ITA MAÑA 0.7.1](https://doi.org/10.5281/zenodo.24012745).
