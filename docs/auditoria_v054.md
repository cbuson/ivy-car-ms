# Auditoria v0.5.4 — seleção de imóveis SICAR federal

Alteração exclusivamente do fluxo federal seletivo: lista aberta, filtro, seleção explícita até 15, perímetros selecionados, temas opcionais, armazenamento e exportação do resultado baixado. A lista permanece disponível após o download. Mudança de seleção exige nova consulta. Pacotes antigos podem ser visualizados, mas não reexportados como seleção verificada. Mantida porta 18769 e a base IndexedDB.

Teste DOM Chromium com dados cartográficos de referência e respostas WFS simuladas: 20 imóveis, limite de 15, seleção de dois, filtro temático exclusivo, exportação de dois códigos, exclusão de CPF, gravação/restauração com IndexedDB simulado e largura móvel de 390 px. Não é teste de conexão SICAR ou de armazenamento físico.

Sem alteração em dados cartográficos, hexágonos, itinerários, CAR estadual ou caderno de campo. Consulta real e CORS continuam pendentes.
