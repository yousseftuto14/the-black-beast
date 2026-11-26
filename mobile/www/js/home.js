/* Module Accueil — extrait de app.js pour isolation. */
(function () {
  'use strict';
  const App = window.App;
  if (!App) { console.error('home.js: window.App manquant'); return; }
  const { state, $, $$, D, E, toast, esc, setHTML } = App;

  function refreshHome() {
    const p = D.player || {};
    const b = E.analyzeBattles(D.battles || []);
    const show = !!state.analyzedTag;
    const t = $('#home-trophies'); if (t) t.textContent = show ? (p.trophies || 0).toLocaleString('fr-FR') : '—';
    const w = $('#home-winrate'); if (w) w.textContent = show && b.total ? Math.round(b.winrate) + '%' : '—';
    const c = $('#home-cards'); if (c) c.textContent = show ? (p.cards || []).length : '—';
    const meta = $('#meta-list');
    if (!meta) return;
    if (!show) {
      meta.innerHTML = '<div class="card"><small>Analysez un tag pour afficher ses statistiques. Aucun compte n’est affiché par défaut.</small></div>';
      return;
    }
    const list = b.matchups.length ? b.matchups : [
      { name: 'Hog Cycle', seen: 6, answers: ['Cannon', 'Musketeer'] },
      { name: 'Golem Beatdown', seen: 5, answers: ['Inferno Tower', 'Bats'] },
      { name: 'Miner Chip', seen: 4, answers: ['Barbarians', 'Valkyrie'] }
    ];
    const max = Math.max.apply(null, list.map(m => m.seen)) || 1;
    meta.innerHTML = list.slice(0, 3).map((m, i) => `
      <div class="meta-item">
        <div class="meta-rank">${i + 1}</div>
        <div class="meta-info"><b>${esc((window.CR_FR || {})[m.key] || m.name)}</b><small>${m.seen} rencontre(s) · réponses : ${esc((m.answers || []).join(', ') || 'défense ciblée')}</small>
          <div class="meta-bar"><span style="width:${Math.round(100 * m.seen / max)}%"></span></div>
        </div>
      </div>`).join('');
  }

  // Câblage des boutons d'accès rapide (data-go déjà géré par le core).
  const btnMetaInfo = $('#btn-meta-info');
  if (btnMetaInfo) btnMetaInfo.addEventListener('click', () => {
    const el = $('#meta-explain');
    if (el) el.classList.toggle('hidden');
  });

  window.App.Home = { refreshHome };
  // Compatibilité : le core appelle App.refreshHome()
  window.App.refreshHome = refreshHome;
})();
PY