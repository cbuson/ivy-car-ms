# IVY CAR MS 0.6.6 — API federal externa

Este pacote atualiza os arquivos correspondentes do repositório IVY CAR MS
v0.6.5. Extraia o ZIP na raiz do repositório, substituindo os arquivos de mesmo
nome. Preserve as pastas data, assets e demais arquivos existentes.

1. Publique as alterações no repositório conectado ao GitHub Pages.
2. No Render, crie um Blueprint a partir do mesmo repositório. O arquivo
   render.yaml define um serviço Docker no plano gratuito com /healthz.
3. Aguarde o serviço ficar ativo. Abra /healthz no endereço HTTPS do serviço.
   A resposta esperada é {"status":"ok"}.
4. Em index.html, preencha o atributo content da meta ivy-sicar-remote-api
   com a URL HTTPS do serviço seguida de /api/sicar-wfs e publique a alteração
   no GitHub Pages. Use a URL exibida pelo provedor.
5. No mapa publicado, consulte Reserva Legal Proposta e APP de rios até 10 m
   em duas regiões de Mato Grosso do Sul. Confirme os polígonos e os atributos
   na ficha de uma feição.

O navegador usa o WFS federal diretamente para perímetros; os temas consultam a
API externa quando configurada. A API consulta o GeoServer oficial em tempo
real e não grava cópias estaduais. Ela aceita apenas a rota de leitura, uma lista
de camadas e filtros limitados a Mato Grosso do Sul. O painel e o mapa continuam
hospedados no GitHub Pages. Os utilizadores não precisam de uma conta.
