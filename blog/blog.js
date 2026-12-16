/* Blog MR: filtros e pop-up do diagnóstico */
{
  const lista = document.getElementById('lista');
  document.querySelectorAll('.filtro').forEach(b => b.addEventListener('click', () => {
    document.querySelectorAll('.filtro').forEach(x => x.classList.toggle('on', x === b));
    const c = b.dataset.cat;
    if (lista) lista.querySelectorAll('.cartao').forEach(a => { a.hidden = !!c && a.dataset.cat !== c; });
  }));

  /* pop-up: aparece uma vez por visita, depois que a pessoa leu boa parte da página
     ou quando o mouse sai pelo topo (intenção de sair). Nunca ao abrir a página. */
  const pop = document.getElementById('popup');
  if (pop) {
    let visto = false;
    try { visto = sessionStorage.getItem('mr_pop') === '1'; } catch (e) {}
    const abrir = () => {
      if (visto) return; visto = true;
      try { sessionStorage.setItem('mr_pop', '1'); } catch (e) {}
      const form = document.getElementById('diagnostico');
      if (form) { const r = form.getBoundingClientRect(); if (r.top < innerHeight && r.bottom > 0) return; }
      pop.hidden = false;
    };
    const fechar = () => { pop.hidden = true; };
    pop.querySelector('.pop-x').addEventListener('click', fechar);
    addEventListener('keydown', e => { if (e.key === 'Escape') fechar(); });
    const t0 = Date.now();
    addEventListener('scroll', () => {
      const lido = (scrollY + innerHeight) / document.documentElement.scrollHeight;
      if (lido > 0.55 && Date.now() - t0 > 8000) abrir();
    }, { passive: true });
    document.addEventListener('mouseout', e => { if (!e.relatedTarget && e.clientY <= 0 && Date.now() - t0 > 8000) abrir(); });
  }
}
