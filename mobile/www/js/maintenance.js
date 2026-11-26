/* Module Maintenance — extrait de app.js pour isolation.
   Gère le bandeau, l'écran de maintenance, l'ETA et les boutons Actualiser/Quitter. */
(function () {
  'use strict';
  const App = window.App;
  if (!App) { console.error('maintenance.js: window.App manquant'); return; }
  const { state, $, $$, native, serverBase, go, toast, esc, setHTML } = App;

  let maintEtaTimer = null;
  function updateMaintEta(payload) {
    if (maintEtaTimer) { clearInterval(maintEtaTimer); maintEtaTimer = null; }
    const active = !!(payload && payload.maintenance);
    let seconds = Number(payload && payload.eta_seconds || 0);
    const render = () => {
      const minutes = Math.ceil(seconds / 60);
      const text = seconds > 60 ? '≈ ' + minutes + ' min restantes' : (seconds > 0 ? '≈ bientôt terminé' : '≈ en cours');
      ['#maint-eta', '#maint-eta-lock', '#maint-eta-full'].forEach(sel => {
        const el = $(sel);
        if (!el) return;
        if (!active) { el.classList.add('hidden'); return; }
        el.textContent = text;
        el.classList.remove('hidden');
      });
    };
    render();
    if (active && seconds > 0) {
      maintEtaTimer = setInterval(() => {
        seconds = Math.max(0, seconds - 1);
        render();
        if (seconds <= 0) { clearInterval(maintEtaTimer); maintEtaTimer = null; }
      }, 1000);
    }
  }

  function isOwner() {
    return state.devRole === 'owner' || localStorage.getItem('cr_owner') === '1' ||
      !!(state.you && state.you.admin);
  }

  function applyMaintenance(payload) {
    state.maintPayload = payload;
    const active = !!(payload && payload.maintenance);
    const banner = $('#maint-banner');
    if (banner) banner.classList.toggle('hidden', !active);
    const locked = !!(active && payload.full && !isOwner());
    const full = $('#maintenance-full');
    if (full) full.classList.toggle('hidden', !locked);
    document.body.classList.toggle('maintenance-lock', locked);
    if (locked) {
      setTimeout(() => {
        go('online');
        const chatTab = document.querySelector('.seg-btn[data-tab="chat"]');
        if (chatTab) chatTab.click();
      }, 0);
    }
    updateMaintEta(payload);
    if (active) {
      const message = payload.message || 'THE GOLDEN BEAST est en maintenance';
      const name = 'THE GOLDEN BEAST';
      const textEl = $('#maint-text');
      if (textEl) {
        if (message.toUpperCase().startsWith(name)) {
          const display = name.split(' ').map(w => w.charAt(0) + w.slice(1).toLowerCase()).join(' ');
          setHTML(textEl, `<span class="script">${display}</span> <span class="maint-suffix">est en maintenance</span>`);
        } else if (textEl.textContent !== message) {
          textEl.textContent = message;
        }
      }
    }
  }

  async function checkMaintenance() {
    try {
      const res = await fetch(serverBase().replace(/\/$/, '') + '/api/maintenance', { cache: 'no-store' });
      if (res.ok) applyMaintenance(await res.json());
    } catch (e) { /* serveur indisponible : on garde l'état courant */ }
  }

  function retry() { location.reload(); }

  async function refreshMaintenance() {
    const btn = $('#btn-maint-refresh') || $('#btn-refresh');
    if (btn) btn.classList.add('spinning');
    try { await checkMaintenance(); } catch (e) {}
    if (!(state.maintPayload && state.maintPayload.maintenance)) location.reload();
    if (btn) btn.classList.remove('spinning');
  }

  function quitApp() {
    const r = native('exit', {});
    if (!r || r.error) {
      try { window.close(); } catch (e) {}
      toast("Fermez l'application depuis le lanceur si elle reste ouverte.");
    }
  }

  const btnMaintQuit = $('#btn-maint-quit');
  if (btnMaintQuit) btnMaintQuit.addEventListener('click', quitApp);
  const btnMaintRefresh = $('#btn-maint-refresh');
  if (btnMaintRefresh) btnMaintRefresh.addEventListener('click', refreshMaintenance);

  // Exposition pour le core
  window.App.Maintenance = {
    updateMaintEta, isOwner, applyMaintenance, checkMaintenance, retry,
    refreshMaintenance, quitApp
  };
  // Compatibilité : le core et le HTML référencent App.applyMaintenance, App.checkMaintenance, etc.
  Object.assign(window.App, window.App.Maintenance);
})();
PY