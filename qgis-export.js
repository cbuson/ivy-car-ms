'use strict';

const IvyQgisExport = (() => {
  const sizeLimit = 20 * 1024 * 1024;

  function render() {
    const area = bounds();
    const layers = catalog.filter(layer => enabled.has(layer.id) && data.has(layer.id))
      .map(layer => ({
        layer,
        features: data.get(layer.id).features.filter(feature =>
          feature.geometry && overlaps(feature.bbox, area))
      }));
    open('layers', 'Exportar para QGIS');
    body.innerHTML = `
      <p class="lead">Escolha entre as camadas carregadas na área visível ao abrir este painel.</p>
      <p>Área fixada (oeste, sul, leste, norte): ${area.map(value => value.toFixed(5)).join(', ')}.</p>
      <fieldset><legend>Camadas do mapa</legend>
        ${layers.map(({layer, features}, index) => `
          <p><label><input type="checkbox" data-export-layer="${index}" ${features.length ? '' : 'disabled'}>
          ${esc(layer.name)} · ${features.length} feições</label><br>
          <small>${esc(layer.source)} · ${esc(layer.license || 'Consultar os termos da fonte')}</small></p>
        `).join('') || '<p>Ative e carregue as camadas desejadas no mapa.</p>'}
      </fieldset>
      <p><label><input type="checkbox" id="qgis-field"> Incluir observações e percursos do Caderno de Campo nesta área, com localização e notas</label></p>
      <p><label><input type="checkbox" id="qgis-terms"> Confirmei que as fontes das camadas marcadas permitem a exportação para o uso pretendido.</label></p>
      <div class="buttons">
        <button id="qgis-download" class="primary">Baixar seleção</button>
        <button id="qgis-help">Como exportar</button>
        <button id="qgis-map">Voltar ao mapa</button>
      </div>
      <p id="qgis-status" role="status"></p>`;
    $('qgis-map').onclick = close;
    $('qgis-help').onclick = () => IvyHelp.show('qgis');
    $('qgis-download').onclick = () => {
      const status = $('qgis-status');
      try {
        const selected = [...body.querySelectorAll('[data-export-layer]:checked')]
          .map(input => layers[Number(input.dataset.exportLayer)]);
        if (selected.length && !$('qgis-terms').checked) {
          throw Error('Confira as condições das fontes e confirme o uso pretendido.');
        }
        if ($('qgis-field').checked) {
          const field = IvyField.exportMapFeatures(area);
          if (!field.length) throw Error('Sem observações ou percursos com localização nesta área.');
          selected.push(...field);
        }
        if (!selected.length) throw Error('Marque ao menos uma camada ou inclua os registros de campo.');
        const now = new Date().toISOString();
        const encoder = new TextEncoder();
        let bytes = 0;
        const files = selected.map(({layer, features}, index) => {
          const name = String(index + 1).padStart(2, '0') + '-' +
            norm(layer.id).replace(/[^a-z0-9_-]/g, '-');
          const metadata = {
            camada: layer.name,
            fonte: layer.source,
            url: layer.url || null,
            data_fonte_ou_consulta: layer.date || null,
            direitos: layer.license || 'Consultar os termos da fonte',
            nota: layer.note || null,
            exportado_em: now,
            extensao_selecao: area,
            criterio: 'Interseção pela caixa envolvente, sem recorte de geometria.',
            quantidade: features.length
          };
          const content = encoder.encode(JSON.stringify({
            type: 'FeatureCollection', name, ivy_car: metadata, features
          }));
          bytes += content.length;
          if (bytes > sizeLimit) throw Error('Seleção acima de 20 MiB. Aproxime o mapa ou marque menos camadas.');
          return {name: name + '.geojson', content, metadata};
        });
        const filename = 'ivy-car-qgis-' + now.slice(0, 10);
        if (files.length === 1) {
          download(filename + '-' + files[0].name, files[0].content, 'application/geo+json');
        } else {
          const manifest = files.map(file => ({arquivo: file.name, ...file.metadata}));
          const archive = IvyFieldCore.zip([
            ...files,
            {name: 'fontes.json', content: JSON.stringify(manifest, null, 2)}
          ]);
          download(filename + '.zip', archive, 'application/zip');
        }
        status.textContent = `Download preparado com ${files.length} camada(s).`;
      } catch (error) {
        status.textContent = error.message;
      }
    };
  }

  return Object.freeze({render});
})();
