/* Instrumentos experimentais para IVY CAR. Conceito de campo inspirado em
   ITA MAÑA 0.7.1, Carlos Busón Buesa (MIT), DOI 10.5281/zenodo.24012745. */
'use strict';
const IvyInstruments = (() => {
  const rad = Math.PI / 180;
  const wrap = angle => (angle % 360 + 360) % 360;
  const limit = 30;
  const labels = {single: 'Leitura avulsa', a: 'Referência A', b: 'Alvo B', check: 'Retorno a A'};
  const directions = {edge: 'Borda longa do aparelho', camera: 'Eixo da câmera traseira'};
  const text = (value, unit = '°') => value == null ? 'indisponível' : value.toFixed(1) + unit;

  function cameraPose(event) {
    if (!Number.isFinite(event.beta) || !Number.isFinite(event.gamma)) return null;
    // Rear optical axis is device -Z in the browser's Z-X-Y rotation convention.
    const beta = event.beta * rad;
    const gamma = event.gamma * rad;
    const horizontalX = -Math.sin(gamma);
    const horizontalY = Math.sin(beta) * Math.cos(gamma);
    const up = -Math.cos(beta) * Math.cos(gamma);
    const inclination_deg = Math.atan2(up, Math.hypot(horizontalX, horizontalY)) / rad;
    const absolute = Math.hypot(horizontalX, horizontalY) > .08 &&
      event.absolute === true && Number.isFinite(event.alpha);
    return {
      inclination_deg,
      heading_deg: absolute ? wrap(Math.atan2(horizontalX, horizontalY) / rad - event.alpha) : null,
      reference: absolute ? 'Referência absoluta do navegador (norte não verificado)' : null,
      timestamp: new Date().toISOString()
    };
  }

  function clean(items) {
    if (!Array.isArray(items)) return [];
    return items.slice(0, limit).filter(item => item && Object.hasOwn(labels, item.role) &&
      Object.hasOwn(directions, item.axis) && Number.isFinite(item.inclination_deg) &&
      Math.abs(item.inclination_deg) <= 90 && typeof item.timestamp === 'string' &&
      Number.isFinite(Date.parse(item.timestamp))).map(item => ({
      role: item.role,
      axis: item.axis,
      inclination_deg: item.inclination_deg,
      heading_deg: Number.isFinite(item.heading_deg) && item.heading_deg >= 0 &&
        item.heading_deg < 360 ? item.heading_deg : null,
      reference: typeof item.reference === 'string' ? item.reference.slice(0, 150) : null,
      timestamp: new Date(item.timestamp).toISOString()
    }));
  }

  function difference(from, to) {
    if (!from || !to || from.axis !== to.axis) return null;
    return {
      vertical: to.inclination_deg - from.inclination_deg,
      horizontal: from.heading_deg == null || to.heading_deg == null ||
        !from.reference || from.reference !== to.reference ? null :
        wrap(to.heading_deg - from.heading_deg + 180) - 180
    };
  }

  function describe(items) {
    const lines = items.map(item => `${labels[item.role]} · ${directions[item.axis]} · elevação ${text(item.inclination_deg)} · azimute ${text(item.heading_deg)} · ${item.timestamp}${item.reference ? ' · ' + item.reference : ''}`);
    const a = items.findLast(item => item.role === 'a');
    const b = items.findLast(item => item.role === 'b');
    const check = items.findLast(item => item.role === 'check');
    for (const [label, result] of [['Diferença A → B', difference(a, b)], ['Desvio no retorno a A', difference(a, check)]]) {
      if (result) lines.push(`${label} · vertical ${text(result.vertical)} · horizontal ${text(result.horizontal)}`);
    }
    return lines;
  }

  function mount(root, {initial, read, changed, photo}) {
    let items = clean(initial);
    let stream;
    let cameraRequest = 0;
    root.innerHTML = `<p class="hint">Use a borda do aparelho ou ligue a câmera traseira para visar um alvo. Leituras experimentais e sujeitas a interferência. O retorno a A verifica a repetição da leitura.</p>
      <div class="buttons"><button type="button" data-camera>Ligar câmera</button><button type="button" data-photo hidden>Fotografar alvo</button></div>
      <div class="fc-viewfinder" hidden style="position:relative;max-width:420px;background:#172623">
        <video autoplay muted playsinline style="width:100%;max-height:40vh;display:block"></video>
        <span aria-hidden="true" style="position:absolute;inset:50% auto auto 50%;transform:translate(-50%,-50%);color:white;text-shadow:0 0 4px black;font:38px system-ui;pointer-events:none">⊕</span>
      </div>
      <p data-live class="hint"></p>
      <div class="buttons"><button type="button" data-role="single">Guardar leitura</button><button type="button" data-role="a">Fixar A</button><button type="button" data-role="b">Visar B</button><button type="button" data-role="check">Retornar a A</button></div>
      <p data-message role="status" class="hint"></p><ol data-readings></ol><button type="button" data-undo>Remover última leitura</button>`;
    const find = selector => root.querySelector(selector);
    const view = find('.fc-viewfinder');
    const video = find('video');
    const camera = find('[data-camera]');
    const photoButton = find('[data-photo]');
    const message = value => { find('[data-message]').textContent = value; };
    const axis = () => stream ? 'camera' : 'edge';

    function redraw() {
      const list = find('[data-readings]');
      list.replaceChildren(...describe(items).map(line => {
        const li = document.createElement('li');
        li.textContent = line;
        return li;
      }));
      find('[data-undo]').disabled = !items.length;
      const a = items.findLast(item => item.role === 'a');
      const b = items.findLast(item => item.role === 'b');
      find('[data-role=b]').disabled = !a || a.axis !== axis() || !!b;
      find('[data-role=check]').disabled = !b || b.axis !== axis() || items.some(item => item.role === 'check');
    }
    function tick() {
      const reading = read(axis());
      const line = reading && Date.now() - Date.parse(reading.timestamp) < 2500
        ? `${directions[axis()]} · elevação ${text(reading.inclination_deg)} · azimute ${text(reading.heading_deg)}`
        : 'Ative os sensores e aguarde uma leitura.';
      const live = find('[data-live]');
      if (live.textContent !== line) live.textContent = line;
    }
    function stop() {
      cameraRequest++;
      stream?.getTracks().forEach(track => track.stop());
      stream = null;
      video.srcObject = null;
      view.hidden = photoButton.hidden = true;
      camera.disabled = false;
      camera.textContent = 'Ligar câmera';
      redraw();
      tick();
    }
    camera.onclick = async () => {
      if (stream) { stop(); return; }
      if (!navigator.mediaDevices?.getUserMedia) { message('Câmera indisponível neste navegador.'); return; }
      const ticket = ++cameraRequest;
      camera.disabled = true;
      try {
        const next = await navigator.mediaDevices.getUserMedia({video: {facingMode: {exact: 'environment'}}, audio: false});
        if (ticket !== cameraRequest || document.hidden || !root.isConnected) {
          next.getTracks().forEach(track => track.stop());
          return;
        }
        stream = next;
        video.srcObject = next;
        view.hidden = photoButton.hidden = false;
        camera.textContent = 'Desligar câmera';
        redraw();
      } catch {
        if (ticket === cameraRequest) message('Não foi possível abrir a câmera traseira. Use a borda do aparelho ou anexe uma foto na ficha.');
      } finally {
        if (ticket === cameraRequest) camera.disabled = false;
      }
    };
    photoButton.onclick = () => {
      if (!video.videoWidth) { message('Aguarde a imagem da câmera.'); return; }
      const canvas = document.createElement('canvas');
      const scale = Math.min(1, 1600 / Math.max(video.videoWidth, video.videoHeight));
      canvas.width = Math.round(video.videoWidth * scale);
      canvas.height = Math.round(video.videoHeight * scale);
      canvas.getContext('2d').drawImage(video, 0, 0, canvas.width, canvas.height);
      canvas.toBlob(blob => {
        if (blob && root.isConnected) photo(new File([blob], 'alvo.jpg', {type: 'image/jpeg'}));
      }, 'image/jpeg', .9);
    };
    root.querySelectorAll('[data-role]').forEach(button => button.onclick = () => {
      const reading = read(axis());
      if (!reading || Date.now() - Date.parse(reading.timestamp) >= 2500) {
        message('Sem leitura recente. Ative os sensores e aguarde.');
        return;
      }
      const role = button.dataset.role;
      const retained = role === 'a' ? items.filter(item => item.role === 'single') : items;
      if (retained.length >= limit) { message('Limite de 30 leituras por ficha.'); return; }
      if (role === 'a' && retained.length !== items.length &&
        !confirm('Substituir a sequência A → B → A já registrada?')) return;
      items = clean([...retained, {...reading, axis: axis(), role}]);
      changed(items);
      redraw();
      message('Leitura registrada no rascunho.');
    });
    find('[data-undo]').onclick = () => {
      items = items.slice(0, -1);
      changed(items);
      redraw();
      message('Última leitura removida.');
    };
    redraw();
    tick();
    return {tick, stop};
  }

  return Object.freeze({cameraPose, clean, difference, describe, mount});
})();
if (typeof module !== 'undefined') module.exports = IvyInstruments;
