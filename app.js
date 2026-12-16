/* MR Assessoria — comportamento compartilhado */
{
  const FONE = '5547992125279';
  const $ = s => document.querySelector(s);

  /* menu do celular */
  const mb = $('.menu-btn'), nav = $('.topo nav');
  if (mb && nav) mb.addEventListener('click', () => { const ab = nav.classList.toggle('aberto'); mb.setAttribute('aria-expanded', ab); });
  if (nav) nav.addEventListener('click', e => { if (e.target.closest('a')) { nav.classList.remove('aberto'); mb && mb.setAttribute('aria-expanded', 'false'); } });

  /* prints ampliados */
  const dlg = $('#zoom');
  if (dlg) {
    document.addEventListener('click', e => {
      const b = e.target.closest('[data-print]'); if (!b) return;
      const box = dlg.querySelector('.imgs'); box.innerHTML = '';
      b.dataset.print.split('|').forEach(src => { const i = new Image(); i.src = src; i.alt = 'Print original'; box.appendChild(i); });
      dlg.querySelector('.leg').textContent = b.dataset.legenda || '';
      if (dlg.showModal) dlg.showModal(); else dlg.setAttribute('open', '');
    });
    dlg.querySelector('.fechar').onclick = () => dlg.close();
    dlg.addEventListener('click', e => { if (e.target === dlg) dlg.close(); });
  }

  /* barra fixa no celular: some no topo da página e perto do formulário */
  const fixa = $('#fixa');
  if (fixa) {
    const vis = {};
    const atual = () => fixa.classList.toggle('on', !vis.topo && !vis.form);
    if ('IntersectionObserver' in window) {
      const io = new IntersectionObserver(en => { en.forEach(x => { vis[x.target.dataset.k] = x.isIntersecting; }); atual(); });
      const t = $('[data-fixa-topo]'); if (t) { t.dataset.k = 'topo'; io.observe(t); }
      const f = $('[data-fixa-form]'); if (f) { f.dataset.k = 'form'; io.observe(f); }
      atual();
    } else fixa.classList.add('on');
  }

  /* formulário de diagnóstico */
  const f = $('#lead');
  if (f) {
    const erro = $('#erro'), zap = f.elements.zap;
    zap.addEventListener('input', () => {
      const d = zap.value.replace(/\D/g, '').slice(0, 11); let o = d;
      if (d.length > 2) o = '(' + d.slice(0, 2) + ') ' + d.slice(2);
      if (d.length > 7) o = '(' + d.slice(0, 2) + ') ' + d.slice(2, d.length - 4) + '-' + d.slice(-4);
      zap.value = o;
    });
    f.addEventListener('change', e => {
      if (e.target.name !== 'perfil') return;
      const rev = e.target.value === 'Revendedor';
      $('#avisoRev').hidden = !rev; $('#campos').hidden = rev; erro.textContent = '';
    });
    f.addEventListener('submit', async e => {
      e.preventDefault();
      const v = n => ((f.elements[n] && f.elements[n].value) || '').trim();
      const perfil = (f.querySelector('input[name=perfil]:checked') || {}).value || '';
      const d = v('zap').replace(/\D/g, '');
      const falta = !perfil ? 'Escolha se a empresa é fabricante ou importadora.'
        : !v('nome') ? 'Preencha o seu nome.'
        : (d.length < 10 || d.length > 11) ? 'Confira o WhatsApp: use DDD e número, por exemplo (47) 99999-9999.'
        : !v('empresa') ? 'Preencha o nome da empresa.'
        : !f.elements.aceite.checked ? 'Marque que concorda com a Política de Privacidade.' : '';
      if (falta) { erro.textContent = falta; return; }
      if (perfil === 'Revendedor') return;
      const dados = { Nome: v('nome'), Empresa: v('empresa'), Perfil: perfil, Segmento: v('nicho'), WhatsApp: v('zap'), Faturamento: v('fat') || 'não informado', Pagina: location.pathname };
      const botao = f.querySelector('button[type=submit]');
      if (botao) { botao.disabled = true; botao.dataset.txt = botao.dataset.txt || botao.textContent; botao.textContent = 'Enviando...'; }
      erro.textContent = '';
      let enviado = false;
      try {
        const resp = await fetch('https://api.web3forms.com/submit', { method: 'POST', headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
          body: JSON.stringify(Object.assign({ access_key: '097a5f18-19eb-4f9d-85a1-fee905ed2405', subject: 'Novo lead pelo site MR: ' + dados.Empresa, from_name: 'Site MR Assessoria', Aceite_LGPD: 'Sim', botcheck: '' }, dados)) });
        const json = await resp.json().catch(() => ({}));
        enviado = resp.ok && json.success !== false;
      } catch (err) { enviado = false; }
      if (botao) { botao.disabled = false; botao.textContent = botao.dataset.txt; }
      if (!enviado) {
        erro.innerHTML = 'Não conseguimos enviar agora. <a href="https://wa.me/' + FONE + '?text=' + encodeURIComponent('Olá! Quero o diagnóstico gratuito da MR. Empresa: ' + dados.Empresa) + '" target="_blank" rel="noopener">Fale com a gente no WhatsApp</a> ou tente de novo.';
        return;
      }
      /* Conversao so depois que o envio foi confirmado */
      try {
        if (window.fbq) window.fbq('track', 'Lead');
        if (window.gtag) { window.gtag('event', 'generate_lead', { method: 'formulario_site' }); window.gtag('event', 'conversion', { 'send_to': 'AW-18627342293/M451CJX0vMkdENXfmrJF', 'value': 1.0, 'currency': 'BRL' }); }
      } catch (err) {}
      const msg = 'Olá! Acabei de pedir o diagnóstico gratuito pelo site da MR.\n\nNome: ' + dados.Nome + '\nEmpresa: ' + dados.Empresa + '\nPerfil: ' + dados.Perfil + '\nSegmento: ' + (dados.Segmento || 'não informado') + '\nFaturamento mensal: ' + dados.Faturamento;
      $('#okZap').href = 'https://wa.me/' + FONE + '?text=' + encodeURIComponent(msg);
      $('#okTit').textContent = 'Pedido recebido, ' + dados.Nome.split(' ')[0] + '.';
      erro.textContent = ''; f.hidden = true; $('#ok').hidden = false;
      $('#ok').scrollIntoView({ behavior: 'smooth', block: 'center' });
    });
  }
}
