# Auditoria v0.5.1

- 25 testes Python (18 anteriores, 7 novos) e 2 testes JS do cliente seletivo: aprovados.
- Teste JS anterior de caderno de campo: aprovado.
- Sintaxe JS e compilação dos módulos Python: aprovadas.
- Servidor local: HTTP 200 e `/api/estado` confirmou a versão 0.5.1.
- 49 camadas locais originais e todos os arquivos de dados da versão 0.4.9 mantidos byte a byte.
- 51 tipos WFS identificados no complemento Consulta SICAR 1.0.1; catálogo não equivale a 51 camadas baixadas.
- Bloqueio DNS do domínio consulta.car.gov.br neste ambiente; chamadas reais e CORS não verificados. Chromium bloqueou navegação localhost; teste integrado de interface/IndexedDB não concluído.
- Sem alteração dos cálculos, malha desativada inicialmente.
- Silos: aquisição anterior preservada, não incluídos nesta entrega.
