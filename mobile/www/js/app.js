/* Contrôleur de l'application mobile Clash Intelligence. */
(function () {
  'use strict';
  const $ = s => document.querySelector(s);
  const $$ = s => Array.from(document.querySelectorAll(s));
  const D = window.CR_DATA || {};
  const E = window.Engine;

  const state = {
    mode: 'demo',
    config: {
      version: '1.0.0', maintenance: false,
      serverUrl: localStorage.getItem('cr_server') || 'http://127.0.0.1:5001',
      token: localStorage.getItem('cr_token') || ''
    },
    nickname: localStorage.getItem('cr_nick') || '',
    onlineTab: 'members',
    pickMode: 'lock',
    pickFilter: 'all',
    pickType: 'all',
    sortBy: 'name',
    tournamentView: 'community',
    locked: new Set(),
    excluded: new Set(),
    members: [],
    messages: [],
    lastMessageId: 0,
    polling: null,
    recorder: null,
    chunks: []
  };

  /* ---------- Utilitaires ---------- */
  function toast(msg) {
    const el = $('#toast');
    el.textContent = msg;
    el.classList.remove('hidden');
    clearTimeout(toast._t);
    toast._t = setTimeout(() => el.classList.add('hidden'), 2600);
  }
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  }
  function splitList(v) { return (v || '').split(/[;,]/).map(x => x.trim()).filter(Boolean); }
  function fmtDuration(s) {
    s = Math.max(0, Math.round(s || 0));
    if (s < 60) return s + 's';
    const m = Math.floor(s / 60);
    if (m < 60) return m + ' min';
    const h = Math.floor(m / 60);
    return h + ' h ' + String(m % 60).padStart(2, '0') + ' min';
  }
  function normalizeTag(v) {
    let t = String(v || '').trim().replace(/\s+/g, '').toUpperCase();
    if (!t.startsWith('#')) t = '#' + t;
    return t;
  }
  function setProgress(p, text) {
    $('#loader-fill').style.width = p + '%';
    if (text) $('#splash-status').textContent = text;
  }

  /* ---------- Pont natif Android ---------- */
  function native(method, payload) {
    try {
      if (window.AndroidBridge && typeof window.AndroidBridge.call === 'function') {
        const r = window.AndroidBridge.call(method, payload || '{}');
        return r ? JSON.parse(r) : null;
      }
    } catch (e) { console.warn('native error', method, e); }
    return null;
  }
  function networkUp() {
    const n = native('isOnline');
    return !!(n && n.online) || navigator.onLine;
  }

  /* ---------- Démarrage ---------- */
  async function boot() {
    setProgress(12, 'Chargement de la configuration…');
    let cfg = null;
    try {
      const res = await fetch('version.json', { cache: 'no-store' });
      if (res.ok) cfg = await res.json();
    } catch (e) { /* fichier absent : valeurs par défaut */ }
    const fromNative = native('getConfig');
    state.config = Object.assign({}, state.config, cfg || {}, fromNative || {});
    $('#version-badge').textContent = 'v' + state.config.version;
    $('#about-version').textContent = 'Version ' + state.config.version;
    $('#maint-version').textContent = 'Version ' + state.config.version;
    $('#server-input').value = state.config.serverUrl || '';
    $('#token-input').value = state.config.token || '';
    $('#btn-save-settings').addEventListener('click', () => {
      state.config.serverUrl = $('#server-input').value.trim();
      state.config.token = $('#token-input').value.trim();
      localStorage.setItem('cr_server', state.config.serverUrl);
      localStorage.setItem('cr_token', state.config.token);
      native('saveSettings', JSON.stringify(state.config));
      toast('Paramètres enregistrés.');
    });

    setProgress(42, 'Vérification du serveur…');
    applyMaintenance(state.config);
    try {
      const remote = await fetch(serverBase().replace(/\/$/, '') + '/api/version', { cache: 'no-store' });
      if (remote.ok) {
        const manifest = await remote.json();
        if (manifest.serverUrl) {
          state.config.serverUrl = manifest.serverUrl;
          localStorage.setItem('cr_server', manifest.serverUrl);
          $('#server-input').value = manifest.serverUrl;
        }
      }
    } catch (e) { /* on garde l'URL connue */ }

    setProgress(72, 'Initialisation du moteur IA…');
    await new Promise(r => setTimeout(r, 350));
    setProgress(100, 'Prêt.');
    await new Promise(r => setTimeout(r, 250));
    $('#splash').classList.add('hidden');
    $('#app').classList.remove('hidden');
    updateNet();
    refreshHome();
    state.locked = new Set(splitList($('#lock-input').value));
    state.excluded = new Set(splitList($('#exclude-input').value));
    renderPicker();
    renderStrategyGuide();
    startPolling();
    checkMaintenance();
    setInterval(checkMaintenance, 10000);

    // Espace de travail privé : maintenance automatique pendant la session,
    // désactivation après 5 minutes sans activité.
    if (new URLSearchParams(location.search).has('annotate')) {
      const adminName = localStorage.getItem('cr_admin') || 'Youssef';
      const setMaintenance = (enabled, full) => fetch('/api/maintenance', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          admin: adminName, maintenance: enabled, full,
          message: 'YOUSSEF THE BLACK BEAST est en maintenance'
        })
      });
      setMaintenance(true, false);
      let idleTimer;
      const resetIdle = () => {
        clearTimeout(idleTimer);
        idleTimer = setTimeout(() => { setMaintenance(false, false); location.reload(); }, 5 * 60 * 1000);
      };
      ['click', 'keydown', 'mousemove'].forEach(evt =>
        document.addEventListener(evt, resetIdle, { passive: true }));
      resetIdle();
    }
    if (state.nickname) $('#nick-input').value = state.nickname;
  }
  function applyMaintenance(payload) {
    const active = !!(payload && payload.maintenance);
    $('#maint-banner').classList.toggle('hidden', !active);
    $('#maintenance-full').classList.toggle('hidden', !(active && payload.full));
    if (active) {
      const message = payload.message || 'YOUSSEF THE BLACK BEAST est en maintenance';
      const name = 'YOUSSEF THE BLACK BEAST';
      if (message.toUpperCase().startsWith(name)) {
        const display = name.split(' ').map(w => w.charAt(0) + w.slice(1).toLowerCase()).join(' ');
        $('#maint-text').innerHTML = `<span class="script">${display}</span><span class="maint-suffix">est en maintenance</span>`;
      } else {
        $('#maint-text').textContent = message;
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

  function updateNet() {
    const up = networkUp();
    $('#net-dot').className = 'dot ' + (up ? 'online' : 'offline');
    $('#net-dot').title = up ? 'En ligne' : 'Hors ligne';
  }

  /* ---------- Navigation ---------- */
  function go(name) {
    $$('.screen').forEach(s => s.classList.toggle('active', s.dataset.screen === name));
    $$('.bottom-nav button').forEach(b => b.classList.toggle('active', b.dataset.go === name));
    window.scrollTo(0, 0);
    if (name === 'online') startPolling();
    if (name === 'arena') loadArenas();
    if (name === 'tournaments') {
      if (state.tournamentView === 'finder') loadFinder(); else loadTournaments();
    }
  }
  $$('[data-go]').forEach(b => b.addEventListener('click', () => go(b.dataset.go)));

  /* ---------- Accueil ---------- */
  function refreshHome() {
    const p = D.player || {};
    const b = E.analyzeBattles(D.battles || []);
    $('#home-trophies').textContent = (p.trophies || 0).toLocaleString('fr-FR');
    $('#home-winrate').textContent = b.total ? Math.round(b.winrate) + '%' : '—';
    $('#home-cards').textContent = (p.cards || []).length;
    const meta = b.matchups.length ? b.matchups : [
      { name: 'Hog Cycle', seen: 6, answers: ['Cannon', 'Musketeer'] },
      { name: 'Golem Beatdown', seen: 5, answers: ['Inferno Tower', 'Bats'] },
      { name: 'Miner Chip', seen: 4, answers: ['Barbarians', 'Valkyrie'] }
    ];
    const max = Math.max.apply(null, meta.map(m => m.seen)) || 1;
    $('#meta-list').innerHTML = meta.slice(0, 3).map((m, i) => `
      <div class="meta-item">
        <div class="meta-rank">${i + 1}</div>
        <div class="meta-info"><b>${esc((window.CR_FR || {})[m.key] || m.name)}</b><small>${m.seen} rencontre(s) · réponses : ${esc((m.answers || []).join(', ') || 'défense ciblée')}</small>
          <div class="meta-bar"><span style="width:${Math.round(100 * m.seen / max)}%"></span></div>
        </div>
      </div>`).join('');
  }

  /* ---------- Analyse ---------- */
  async function fetchApi(path) {
    // Le proxy du serveur communauté détient le token : aucun secret dans l'APK.
    const tag = normalizeTag($('#tag-input').value);
    $('#tag-input').value = tag;
    const encoded = encodeURIComponent(tag);
    const url = serverBase().replace(/\/$/, '') + '/api/cr/' + path.replace('{tag}', encoded);
    const res = await fetch(url, { cache: 'no-store' });
    const data = await res.json().catch(() => ({}));
    if (!res.ok || data.error) throw new Error(data.error || ('HTTP ' + res.status));
    return data;
  }

  async function doAnalyze() {
    const box = $('#analyze-results');
    box.innerHTML = '<div class="card"><span class="spinner"></span> Analyse en cours…</div>';
    try {
      let player, battles, source = 'API officielle';
      try {
        const [p, b] = await Promise.all([fetchApi('players/{tag}'), fetchApi('players/{tag}/battlelog')]);
        player = p; battles = Array.isArray(b) ? b : (b.items || []);
      } catch (_e) {
        player = D.player; battles = D.battles; source = 'snapshot local (serveur indisponible)';
      }
      const profile = {
        name: player.name || 'Joueur', tag: player.tag || normalizeTag($('#tag-input').value),
        kingTowerLevel: player.kingTowerLevel || 0, trophies: player.trophies || 0,
        bestTrophies: player.bestTrophies || 0, expLevel: player.expLevel || player.playerLevel || 0,
        arena: (player.arena || {}).name || '', clan: (player.clan || {}).name || '',
        cards: player.cards || []
      };
      const tr = k => (window.CR_FR || {})[k] || String(k || '').replace(/_/g, ' ');
      const battleIcons = cards => cards.slice(0, 8).map(c => {
        const k = E.key(c && c.name);
        return `<img src="assets/cards/${k}.png" title="${esc(tr(k))}" alt="${esc(tr(k))}">`;
      }).join('');
      const battleRows = (battles || []).map((b, i) => {
        const own = (b.team && b.team[0]) || {};
        const foe = (b.opponent && b.opponent[0]) || {};
        const ownCards = own.cards || own.deck || [];
        const foeCards = foe.cards || foe.deck || [];
        const foeWC = foeCards.filter(c => E.isWC(E.key(c.name))).slice(0, 2).map(c => tr(E.key(c.name))).join(', ') || 'aucune';
        const outcome = b.result || ((own.crowns || 0) > (foe.crowns || 0) ? 'win'
          : (own.crowns || 0) < (foe.crowns || 0) ? 'loss' : 'draw');
        const result = outcome === 'win' ? 'Victoire' : outcome === 'loss' ? 'Défaite' : 'Nul';
        const mode = tr(E.key((b.gameMode || {}).name || 'combat'));
        const time = String(b.battleTime || '').replace('T', ' ').slice(0, 16);
        const note = outcome === 'win'
          ? `Victoire ${own.crowns || 0}-${foe.crowns || 0} : votre deck a mieux cyclé que ${esc(foeWC)}.`
          : `Défaite ${own.crowns || 0}-${foe.crowns || 0} : attention à la win condition adverse (${esc(foeWC)}).`;
        return `<div class="battle-card">
          <div class="battle-head">
            <span class="result ${outcome}">${result}</span>
            <span class="battle-score">${own.crowns || 0} — ${foe.crowns || 0}</span>
            <span class="battle-mode">${esc(mode)}</span>
            <time>${esc(time)}</time>
          </div>
          <div class="battle-decks">
            <div><small>TON DECK</small><div class="battle-icons">${battleIcons(ownCards)}</div></div>
            <div><small>ADVERSAIRE</small><div class="battle-icons">${battleIcons(foeCards)}</div></div>
          </div>
          <div class="battle-note">${note}</div>
        </div>`;
      }).join('') || '<div class="empty">Aucun combat disponible.</div>';
      const deck = E.analyzeDeck(player.currentDeck || [], profile);
      const battle = E.analyzeBattles(battles);
      const pills = arr => arr.map(x => `<span class="pill">${esc(x)}</span>`).join('');
      box.innerHTML = `
        <div class="score-hero">
          <div class="score-label">SCORE DU DECK</div>
          <div><span class="score-num">${deck.score}</span><span class="score-grade">${deck.grade}</span></div>
          <div class="score-label">/ 100</div>
        </div>
        <div class="card">
          <div class="section-title">PROFIL</div>
          <div class="metric"><span>Joueur</span><b>${esc(profile.name)} · ${esc(profile.tag)}</b></div>
          <div class="metric"><span>Source</span><b>${esc(source)}</b></div>
          <div class="metric"><span>Arène</span><b>${esc(profile.arena || '—')}</b></div>
          <div class="metric"><span>Trophées</span><b>${profile.trophies.toLocaleString('fr-FR')} (record ${profile.bestTrophies.toLocaleString('fr-FR')})</b></div>
          <div class="metric"><span>Niveau roi / joueur</span><b>${profile.kingTowerLevel} / ${profile.expLevel}</b></div>
          <div class="metric"><span>Clan</span><b>${esc(profile.clan || '—')}</b></div>
          <div class="metric"><span>Collection</span><b>${profile.cards.length} cartes</b></div>
          <div class="metric"><span>Coût moyen</span><b>${deck.avg.toFixed(2)} élixir</b></div>
          <div class="metric"><span>Attaque / Défense</span><b>${deck.attack} / ${deck.defense} (${esc(deck.balance)})</b></div>
          <div class="metric"><span>Cycle</span><b>${esc(deck.cycle)}</b></div>
          <div class="metric"><span>Courbe</span><b>${Object.entries(deck.curve).filter(x => x[1]).map(x => x[0] + ':' + x[1]).join(' · ')}</b></div>
        </div>
        <div class="card">
          <div class="section-title">COMPOSITION</div>
          <div>${pills(deck.wcs)}</div>
          <div>${pills(deck.spells)}</div>
          <div>${pills(deck.air.map(x => '✈ ' + x))}</div>
          ${deck.under.length ? `<div class="section-title">SOUS-ÉVOLUÉES</div>${pills(deck.under.map(x => x.name + ' ' + x.level + '/' + x.max))}` : ''}
        </div>
        <div class="card">
          <div class="section-title">FORCES</div>
          ${deck.strengths.map(x => `<div class="advice"><i class="pill green">+</i>${esc(x)}</div>`).join('') || '<div class="empty">Aucune force détectée.</div>'}
          <div class="section-title">FAIBLESSES</div>
          ${deck.weaknesses.map(x => `<div class="advice"><i class="pill red">!</i>${esc(x)}</div>`).join('') || '<div class="empty">Aucune faiblesse détectée.</div>'}
          <div class="section-title">RECOMMANDATIONS IA</div>
          ${deck.recs.map(x => `<div class="advice"><i>🧠</i>${esc(x)}</div>`).join('')}
        </div>
        <div class="card">
          <div class="section-title">COMBATS</div>
          <div class="metric"><span>Matchs analysés</span><b>${battle.total || 0}</b></div>
          <div class="metric"><span>Winrate</span><b>${battle.total ? battle.winrate.toFixed(1) + '%' : '—'}</b></div>
          <div class="metric"><span>Couronnes</span><b>${battle.total ? battle.crowns.toFixed(2) + ' / ' + battle.against.toFixed(2) : '—'}</b></div>
          <div class="metric"><span>Forme récente</span><b>${(battle.recent || []).join(' ')}</b></div>
          ${(battle.matchups || []).map(m => `<div class="advice"><i>⚔️</i><b>${esc(m.name)}</b> — ${m.losses} défaite(s) · réponses : ${esc(m.answers.join(', '))}</div>`).join('')}
          <div class="section-title">DERNIERS COMBATS</div>
          ${battleRows}
        </div>`;
    } catch (e) {
      box.innerHTML = `<div class="card"><div class="advice"><i class="pill red">!</i>${esc(e.message)}</div></div>`;
    }
  }
  $('#btn-analyze').addEventListener('click', doAnalyze);

  /* ---------- Decks ---------- */
  /* ---------- Sélecteur visuel de cartes ---------- */
  function cardMeta(key) {
    const cat = (D.catalog || []).find(c => E.key(c.name) === key) || {};
    const owned = ((D.player && D.player.cards) || []).find(c => E.key(c.name) === key) || {};
    return {
      elixir: E.elixir(key),
      level: owned.level || 0,
      rarity: cat.rarity || '',
      type: E.isSpell(key) ? 'spell' : E.isBuilding(key) ? 'building' : 'troop'
    };
  }
  function renderPicker() {
    const el = $('#card-picker');
    const icons = window.CR_ICONS || [];
    const tiles = [];
    icons.forEach(c => {
      const fr = (window.CR_FR || {})[c.key] || c.name;
      const meta = cardMeta(c.key);
      tiles.push({ k: c.key, label: fr, img: `${c.key}.png`, badge: '', meta });
      if (c.evo) tiles.push({ k: `${c.key}_evo`, label: `${fr} Évolution`, img: `${c.key}_evo.png`, badge: 'ÉVO', meta });
      if (c.hero) tiles.push({ k: `${c.key}_hero`, label: `${fr} Héros`, img: `${c.key}_hero.png`, badge: 'HÉROS', meta });
    });
    const filtered = tiles.filter(t => {
      const formOk = state.pickFilter === 'all' ||
        (state.pickFilter === 'evo' && t.badge === 'ÉVO') ||
        (state.pickFilter === 'hero' && t.badge === 'HÉROS');
      const typeOk = state.pickType === 'all' || t.meta.type === state.pickType;
      return formOk && typeOk;
    });
    const rarityOrder = { common: 0, rare: 1, epic: 2, legendary: 3, champion: 4 };
    const byName = (a, b) => a.label.localeCompare(b.label, 'fr');
    filtered.sort((a, b) => {
      switch (state.sortBy) {
        case 'elixir-asc': return a.meta.elixir - b.meta.elixir || byName(a, b);
        case 'elixir-desc': return b.meta.elixir - a.meta.elixir || byName(a, b);
        case 'level-desc': return b.meta.level - a.meta.level || byName(a, b);
        case 'rarity': return (rarityOrder[a.meta.rarity] ?? 9) - (rarityOrder[b.meta.rarity] ?? 9) || byName(a, b);
        default: return byName(a, b);
      }
    });
    el.innerHTML = filtered.map(t => `
      <div class="pick-card ${state.locked.has(t.k) ? 'locked' : ''} ${state.excluded.has(t.k) ? 'excluded' : ''}"
           data-k="${t.k}" title="${esc(t.label)}">
        ${t.badge ? `<span class="variant ${t.badge === 'ÉVO' ? 'evo' : 'hero'}">${t.badge}</span>` : ''}
        <img src="assets/cards/${t.img}" alt="${esc(t.label)}" onerror="this.style.display='none'">
        <span>${esc(t.label)}</span>
        <small class="pick-meta">${t.meta.elixir} el · niv ${t.meta.level}</small>
      </div>`).join('');
    $('#pick-hint').textContent = state.pickMode === 'lock'
      ? `${state.locked.size} verrouillée(s) · cliquez pour verrouiller`
      : `${state.excluded.size} exclue(s) · cliquez pour exclure`;
  }
  function syncPicks() {
    $('#lock-input').value = Array.from(state.locked).join(', ');
    $('#exclude-input').value = Array.from(state.excluded).join(', ');
    renderPicker();
  }
  $$('#picker-filter .seg-btn').forEach(btn => btn.addEventListener('click', () => {
    state.pickFilter = btn.dataset.filter;
    $$('#picker-filter .seg-btn').forEach(b => b.classList.toggle('active', b === btn));
    renderPicker();
  }));
  $$('#picker-type .seg-btn').forEach(btn => btn.addEventListener('click', () => {
    state.pickType = btn.dataset.type;
    $$('#picker-type .seg-btn').forEach(b => b.classList.toggle('active', b === btn));
    renderPicker();
  }));
  $('#picker-sort').addEventListener('change', e => {
    state.sortBy = e.target.value;
    renderPicker();
  });
  $('#card-picker').addEventListener('click', e => {
    const card = e.target.closest('.pick-card');
    if (!card) return;
    const k = card.dataset.k;
    if (state.pickMode === 'lock') {
      state.excluded.delete(k);
      state.locked.has(k) ? state.locked.delete(k) : state.locked.add(k);
    } else {
      state.locked.delete(k);
      state.excluded.has(k) ? state.excluded.delete(k) : state.excluded.add(k);
    }
    syncPicks();
  });
  $$('.seg-btn[data-pick]').forEach(btn => btn.addEventListener('click', () => {
    state.pickMode = btn.dataset.pick;
    $$('.seg-btn[data-pick]').forEach(b => b.classList.toggle('active', b === btn));
    renderPicker();
  }));
  $('#lock-input').addEventListener('change', () => {
    state.locked = new Set(splitList($('#lock-input').value));
    renderPicker();
  });
  $('#exclude-input').addEventListener('change', () => {
    state.excluded = new Set(splitList($('#exclude-input').value));
    renderPicker();
  });

  function renderStrategyGuide() {
    const el = $('#strategy-guide');
    if (!el) return;
    const key = $('#strategy-select').value || 'cycle';
    const guide = (window.STRATEGY_GUIDE || {})[key] || (window.STRATEGY_GUIDE || {}).cycle;
    if (!guide) return;
    const fr = k => (window.CR_FR || {})[k] || k.replace(/_/g, ' ');
    el.innerHTML = `
      <h4>🧠 ${esc(guide.label)} — pourquoi ça marche</h4>
      <p><b>Principe :</b> ${esc(guide.principle)}</p>
      <p><b>Pourquoi :</b> ${esc(guide.why)}</p>
      <p><b>Synergie clé :</b> ${esc(guide.synergy)}</p>
      <div class="exemple">${guide.example.map(k => `<img src="assets/cards/${k}.png" title="${esc(fr(k))}" alt="${esc(fr(k))}">`).join('')}</div>
      <small>Exemple de deck : ${guide.example.map(fr).join(' · ')}</small>`;
  }
  $('#strategy-select').addEventListener('change', renderStrategyGuide);

  function iconFor(c) {
    const info = (window.CR_ICONS || []).find(x => x.key === c.key) || {};
    if (state.locked.has(c.key + '_hero') && info.hero) return `${c.key}_hero.png`;
    if (c.evo && info.evo) return `${c.key}_evo.png`;
    return `${c.key}.png`;
  }
  function doGenerate() {
    const box = $('#decks-results');
    box.innerHTML = '<div class="card"><span class="spinner"></span> Génération des decks…</div>';
    try {
      const owned = (D.player && D.player.cards) || [];
      const decks = E.generateDecks(owned, {
        lock: splitList($('#lock-input').value),
        exclude: splitList($('#exclude-input').value),
        strategy: $('#strategy-select').value,
        count: 3
      });
      const deckLinks = decks.map(d => {
        const ids = d.cards.map(c => {
          const cat = (D.catalog || []).find(x => E.key(x.name) === c.key);
          return cat ? cat.id : null;
        }).filter(Boolean);
        return 'https://link.clashroyale.com/deck/fr?deck=' + ids.join(';');
      });
      box.innerHTML = decks.map((d, i) => `
        <div class="deck-card">
          <div class="deck-head"><div><h3>#${i + 1} ${esc(d.name)}</h3><small>${d.cards.length} cartes · ${d.avg.toFixed(2)} élixir</small></div>
            <div class="deck-score">${d.score}/100</div></div>
          <div class="card-row">${d.cards.slice().sort((a, b) => E.elixir(a.key) - E.elixir(b.key)).map(c => `
            <div class="mini-card ${c.evo ? 'evo' : ''}">
              <img src="assets/cards/${iconFor(c)}" alt="${esc(c.name)}" onerror="this.src='assets/cards/${c.key}.png';this.onerror=null">
              <b>${esc(c.name)}</b><span>${E.elixir(c.key)} el · n${c.level}</span></div>`).join('')}</div>
          <div class="deck-plan">${esc(d.plan)}</div>
          <div class="deck-section">SYNERGIES</div>
          ${d.synergies.map(s => `<div class="advice"><i class="pill green">+</i>${esc(s)}</div>`).join('')}
          <div class="deck-section">FAIBLESSES</div>
          ${d.weaknesses.map(s => `<div class="advice"><i class="pill red">!</i>${esc(s)}</div>`).join('')}
          <div class="deck-section">JUSTIFICATION DES 8 CARTES</div>
          ${(d.detailed || []).map(s => `<div class="advice"><i>·</i>${esc(s)}</div>`).join('')}
          <div class="deck-section">NIVEAU DE JEU</div>
          <div class="deck-plan">${esc(d.skillNote || '')}</div>
          <div class="deck-actions">
            <a href="${deckLinks[i]}" target="_blank">${esc(deckLinks[i])}</a>
            <button class="btn tiny primary" data-deeplink="${deckLinks[i]}">Ouvrir dans Clash Royale</button>
            <img class="deck-qr" src="${serverBase()}/api/deck/qr?url=${encodeURIComponent(deckLinks[i])}" alt="QR code du deck">
            <small>Activez manuellement les Évolitions / Héros après l'import (limitation du lien Supercell).</small>
          </div>
        </div>`).join('');
      box.querySelectorAll('[data-deeplink]').forEach(b => b.addEventListener('click', () => {
        window.open(b.dataset.deeplink, '_blank');
      }));
    } catch (e) {
      box.innerHTML = `<div class="card"><div class="advice"><i class="pill red">!</i>${esc(e.message)}</div></div>`;
    }
  }
  $('#btn-generate').addEventListener('click', doGenerate);

  /* ---------- Communauté ---------- */
  function serverBase() {
    return state.config.serverUrl || 'http://127.0.0.1:5000';
  }
  async function api(path, options) {
    const res = await fetch(serverBase().replace(/\/$/, '') + path, options);
    if (!res.ok) {
      const body = await res.json().catch(() => ({}));
      throw new Error(body.error || ('Serveur HTTP ' + res.status));
    }
    return await res.json();
  }
  function join() {
    const nick = $('#nick-input').value.trim();
    if (!nick) return toast('Entrez un pseudo.');
    state.nickname = nick;
    localStorage.setItem('cr_nick', nick);
    native('saveNick', { nick });
    toast('Connecté en tant que ' + nick);
    startPolling();
  }
  $('#btn-join').addEventListener('click', join);

  $$('.seg-btn[data-tab]').forEach(btn => btn.addEventListener('click', () => {
    state.onlineTab = btn.dataset.tab;
    $$('.seg-btn[data-tab]').forEach(b => b.classList.toggle('active', b === btn));
    $('#online-members').classList.toggle('hidden', state.onlineTab !== 'members');
    $('#online-chat').classList.toggle('hidden', state.onlineTab !== 'chat');
  }));

  async function poll() {
    if (!state.nickname) return;
    try {
      const channel = encodeURIComponent($('#chat-channel').value || 'général');
      const data = await api('/api/online/state?nick=' + encodeURIComponent(state.nickname) + '&after=' + state.lastMessageId + '&channel=' + channel);
      state.members = data.members || [];
      const msgs = data.messages || [];
      if (msgs.length) {
        msgs.forEach(m => {
          if (m.id > state.lastMessageId) state.lastMessageId = m.id;
          if (!state.messages.some(x => x.id === m.id)) state.messages.push(m);
        });
        renderChat();
      }
      state.you = data.you || {};
      state.level = state.you.level || 0;
      state.maintenance = !!data.maintenance;
      const adminMenu = $('#chat-admin');
      if (adminMenu) adminMenu.classList.remove('hidden');
      renderChatMenu();
      const finderTab = document.querySelector('#finder-tabs button[data-view="finder"]');
      if (finderTab) finderTab.classList.toggle('hidden', state.level < 5);
      if (state.level < 5 && state.tournamentView === 'finder') {
        state.tournamentView = 'community';
        $$('#finder-tabs .seg-btn').forEach(x => x.classList.toggle('active', x.dataset.view === 'community'));
        $('#finder-panel').classList.add('hidden');
        $('#community-panel').classList.remove('hidden');
      }
      renderMembers();
      renderAdmin();
      $('#net-dot').className = 'dot online';
    } catch (e) {
      $('#net-dot').className = 'dot offline';
    }
  }
  function startPolling() {
    if (state.polling) clearInterval(state.polling);
    state.polling = setInterval(poll, 2500);
    poll();
  }
  function renderMembers() {
    const el = $('#online-members');
    if (!state.members.length) { el.innerHTML = '<div class="empty">Aucun membre connecté pour le moment.</div>'; return; }
    el.innerHTML = state.members.map(m => `
      <div class="member"><div class="avatar">${esc((m.nick || '?').charAt(0).toUpperCase())}</div>
        <div><b>${esc(m.nick)} ${m.admin ? '<span class="badge">ADMIN</span>' : ''} ${m.level === 5 && state.maintenance ? '<span class="badge green">● En maintenance</span>' : ''} ${m.muted ? '<span class="badge muted">MUTE</span>' : ''}</b>
          <small>${m.online
            ? `● En ligne depuis ${fmtDuration(m.online_seconds)} (depuis ${esc(m.connected_at)})`
            : `○ Absent depuis ${fmtDuration(m.away_seconds)} (dernière connexion ${esc(m.connected_at)})`}</small></div>
      </div>`).join('');
  }

  /* ---------- Administration (réservée à Youssef / aux admins) ---------- */
  function renderAdmin() {
    const panel = $('#admin-panel');
    if (!state.you || !state.you.admin) { panel.classList.add('hidden'); return; }
    panel.classList.remove('hidden');
    const rows = state.members.filter(m => !m.admin).map(m => `
      <div class="admin-row"><b>${esc(m.nick)}</b><span class="spacer"></span>
        <button class="btn tiny" data-a="mute" data-n="${esc(m.nick)}">Mute 1h</button>
        <button class="btn tiny" data-a="unmute" data-n="${esc(m.nick)}">Unmute</button>
        <button class="btn tiny danger" data-a="ban" data-n="${esc(m.nick)}">Ban</button>
        <button class="btn tiny" data-a="promote" data-n="${esc(m.nick)}">Promouvoir</button>
      </div>`).join('');
    $('#admin-actions').innerHTML = `<div class="section-title">GÉRER LES MEMBRES</div>` +
      (rows || '<div class="empty">Aucun membre à gérer.</div>');
  }
  async function adminAction(action, target) {
    try {
      const r = await api('/api/online/admin/' + action, {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ admin: state.nickname, target, minutes: 60 })
      });
      toast(r.error || `${action} : ${target}`);
      poll();
    } catch (e) { toast(e.message); }
  }
  $('#admin-actions').addEventListener('click', e => {
    const b = e.target.closest('button[data-a]');
    if (b) adminAction(b.dataset.a, b.dataset.n);
  });
  $('#btn-maint-save').addEventListener('click', async () => {
    const message = $('#maint-msg').value.trim() || 'YOUSSEF THE BLACK BEAST est en maintenance';
    try {
      await api('/api/maintenance', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ admin: state.nickname, maintenance: $('#maint-check').checked, message })
      });
      toast('Maintenance mise à jour.');
      checkMaintenance();
    } catch (e) { toast(e.message); }
  });
  function renderChat() {
    const el = $('#chat-messages');
    el.innerHTML = state.messages.slice(-60).map(m => {
      let body = '';
      if (m.type === 'image') body = `<img src="${serverBase()}/uploads/${m.file}" alt="image">`;
      else if (m.type === 'video') body = `<video src="${serverBase()}/uploads/${m.file}" controls></video>`;
      else if (m.type === 'voice') body = `<audio src="${serverBase()}/uploads/${m.file}" controls></audio>`;
      else if (m.type === 'file') body = `📎 <a href="${serverBase()}/uploads/${m.file}" target="_blank">${esc(m.text || 'Fichier')}</a>`;
      else body = esc(m.text || '');
      const mine = m.nick === state.nickname;
      return `<div class="msg ${mine ? 'mine' : 'theirs'}"><span class="msg-author">${esc(m.nick)}</span>${body}</div>`;
    }).join('') || '<div class="empty">Aucun message. Dites bonjour !</div>';
    el.scrollTop = el.scrollHeight;
  }
  async function send(payload) {
    try {
      await api('/api/online/message', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(Object.assign({
          nick: state.nickname, channel: $('#chat-channel').value || 'général'
        }, payload))
      });
      poll();
    } catch (e) { toast('Envoi impossible : ' + e.message); }
  }
  $('#btn-send').addEventListener('click', () => {
    const text = $('#chat-input').value.trim();
    if (!text) return;
    send({ type: 'text', text });
    $('#chat-input').value = '';
  });
  $('#chat-input').addEventListener('keydown', e => { if (e.key === 'Enter') $('#btn-send').click(); });

  function readAsDataURL(file) {
    return new Promise((resolve, reject) => {
      const r = new FileReader();
      r.onload = () => resolve(String(r.result).split(',')[1] || '');
      r.onerror = reject;
      r.readAsDataURL(file);
    });
  }
  async function sendFile(file, type) {
    if (!state.nickname) return toast('Connectez-vous d’abord.');
    if (!file) return;
    if (file.size > 12 * 1024 * 1024) return toast('Fichier trop volumineux (12 Mo max).');
    toast('Envoi en cours…');
    const data = await readAsDataURL(file);
    await send({ type, data, mime: file.type, name: file.name });
    toast('Envoyé !');
  }
  $('#btn-image').addEventListener('click', () => $('#image-input').click());
  $('#btn-video').addEventListener('click', () => $('#video-input').click());
  $('#image-input').addEventListener('change', e => sendFile(e.target.files[0], 'image'));
  $('#video-input').addEventListener('change', e => sendFile(e.target.files[0], 'video'));
  $('#btn-file').addEventListener('click', () => $('#file-input').click());
  $('#file-input').addEventListener('change', async e => {
    const file = e.target.files[0];
    if (!file || !state.nickname) return;
    if (file.size > 12 * 1024 * 1024) return toast('Fichier trop volumineux (12 Mo max).');
    toast('Envoi du fichier…');
    const data = await readAsDataURL(file);
    await send({ type: 'file', data, mime: file.type, name: file.name, text: file.name });
    toast('Fichier envoyé !');
  });

  async function toggleVoice() {
    if (state.recorder && state.recorder.state === 'recording') {
      state.recorder.stop();
      return;
    }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      state.chunks = [];
      state.recorder = new MediaRecorder(stream);
      state.recorder.ondataavailable = e => { if (e.data.size) state.chunks.push(e.data); };
      state.recorder.onstop = async () => {
        stream.getTracks().forEach(t => t.stop());
        $('#voice-overlay').classList.add('hidden');
        const blob = new Blob(state.chunks, { type: state.recorder.mimeType || 'audio/webm' });
        if (!state.nickname) return toast('Connectez-vous d’abord.');
        const buf = await blob.arrayBuffer();
        const bytes = new Uint8Array(buf);
        let bin = '';
        for (let i = 0; i < bytes.length; i += 8192) bin += String.fromCharCode.apply(null, bytes.subarray(i, i + 8192));
        await send({ type: 'voice', data: btoa(bin), mime: blob.type, name: 'voice.webm' });
        toast('Note vocale envoyée !');
      };
      state.recorder.start();
      $('#voice-overlay').classList.remove('hidden');
    } catch (e) { toast('Micro indisponible : ' + e.message); }
  }
  $('#btn-voice').addEventListener('click', toggleVoice);
  $('#btn-stop-voice').addEventListener('click', () => { if (state.recorder) state.recorder.stop(); });

  /* ---------- Finder mondial des tournois ---------- */
  /* ---------- Arènes : arbre 1v1 / 2v2 ---------- */
  function playApplause() {
    try {
      const Ctx = window.AudioContext || window.webkitAudioContext;
      const ctx = new Ctx();
      for (let i = 0; i < 22; i++) {
        const dur = 0.05, buf = ctx.createBuffer(1, ctx.sampleRate * dur, ctx.sampleRate);
        const chan = buf.getChannelData(0);
        for (let j = 0; j < chan.length; j++) chan[j] = (Math.random() * 2 - 1) * (1 - j / chan.length);
        const src = ctx.createBufferSource(), gain = ctx.createGain();
        src.buffer = buf; gain.gain.value = 0.16;
        src.connect(gain).connect(ctx.destination);
        src.start(ctx.currentTime + i * 0.075);
      }
    } catch (e) { /* audio non disponible */ }
  }
  async function loadArenas() {
    if ($('#arena-nick') && state.nickname) $('#arena-nick').value = state.nickname;
    try {
      const list = await api('/api/brackets');
      $('#arena-list').innerHTML = list.length ? list.map(b => `
        <div class="tournament">
          <h3>⚔️ ${esc(b.title)}</h3>
          <div class="meta-line"><span class="pill green">${esc(b.mode)}</span>
            <span class="pill">${b.players}/8 inscrits</span>
            ${b.winner ? `<span class="pill gold">👑 ${esc(b.winner)}</span>` : ''}</div>
          <div class="tag-row"><button class="btn tiny" data-arena="${b.id}">Voir l'arbre</button>
            <button class="btn tiny primary" data-arena-join="${b.id}">Rejoindre</button></div>
        </div>`).join('') : '<div class="empty">Aucune arène. Créez la vôtre !</div>';
      $$('#arena-list [data-arena]').forEach(b => b.addEventListener('click', () => openArena(b.dataset.arena)));
      $$('#arena-list [data-arena-join]').forEach(b => b.addEventListener('click', async () => {
        const nick = $('#arena-nick').value.trim();
        if (!nick) return toast('Entrez un pseudo avant de rejoindre.');
        try {
          const r = await api('/api/brackets/' + b.dataset.arenaJoin + '/join', {
            method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ nick, partner: $('#arena-partner').value.trim() })
          });
          toast('Inscrit en position ' + r.slot); loadArenas();
        } catch (e) { toast(e.message); }
      }));
    } catch (e) { $('#arena-list').textContent = e.message; }
  }
  async function openArena(id) {
    try {
      const b = await api('/api/brackets/' + id);
      const rounds = [['qualifications', 'Qualifications'], ['quart', 'Quarts de finale'],
                      ['demi', 'Demi-finales'], ['finale', 'Finale 👑']];
      const entries = b.entries || [];
      const results = b.results || [];
      $('#arena-detail').innerHTML = `<div class="card"><h3>${esc(b.title)} — ${esc(b.mode)}</h3>
        <div class="arena-tree">` + rounds.map(([key, label]) => `
          <div class="arena-round"><h4>${label}</h4>` +
            (key === 'qualifications'
              ? entries.map(e => `<div class="arena-slot">${esc(e.nick)}${e.partner ? ' + ' + esc(e.partner) : ''}</div>`).join('')
              : [1, 2, 4, 8][rounds.findIndex(r => r[0] === key)].toString().split('').map(() => '').map((_, i) => {
                  const res = results.find(r => r.round === key && r.match_index === i);
                  return `<div class="arena-slot ${res ? 'winner' : ''}">${res ? '👑 ' + esc(res.winner) : '— vs —'}</div>`;
                }).join('')) +
          `</div>`).join('') +
        `</div>
        <div class="input-row"><input id="arena-round" placeholder="round (quart/demi/finale)">
          <input id="arena-winner" placeholder="Gagnant">
          <button class="btn primary" id="btn-arena-result">Valider</button></div>
        ${b.winner ? `<div class="arena-crown">👑 ${esc(b.winner)}</div>` : ''}
      </div>`;
      $('#btn-arena-result').addEventListener('click', async () => {
        try {
          const r = await api('/api/brackets/' + id + '/result', {
            method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
              nick: $('#arena-nick').value.trim(),
              round: $('#arena-round').value.trim(),
              match_index: 0, winner: $('#arena-winner').value.trim()
            })
          });
          if (r.applause) { playApplause(); toast('👑 Couronne décernée à ' + r.winner + ' !'); }
          openArena(id);
        } catch (e) { toast(e.message); }
      });
    } catch (e) { $('#arena-detail').textContent = e.message; }
  }
  $('#btn-arena-create').addEventListener('click', async () => {
    try {
      await api('/api/brackets', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ title: $('#arena-title').value.trim(), mode: $('#arena-mode').value, nick: $('#arena-nick').value.trim() })
      });
      $('#arena-title').value = ''; toast('Arène créée !'); loadArenas();
    } catch (e) { toast(e.message); }
  });

  async function loadFinder() {
    const el = $('#finder-list');
    el.innerHTML = '<div class="card"><span class="spinner"></span> Recherche du tournoi spécial Blackbeast…</div>';
    try {
      const r = await api('/api/tournaments/finder?admin=' + encodeURIComponent(state.nickname || ''));
      const regionOf = name => {
        const n = String(name || '').toLowerCase();
        if (/france|franç|tournoi|belgique|suisse|québec|paris|lyon/.test(n)) return '🇫🇷 France / francophone';
        if (/españa|espana|torneo|mexico|méxico|argentina|colombia|peru/.test(n)) return '🇪🇸 Espagnol';
        if (/brasil|brasil|portugal|torneio|são paulo/.test(n)) return '🇧🇷 Portugais';
        if (/italia|italie|torneo/.test(n)) return '🇮🇹 Italien';
        if (/deutsch|germany|turnier|österreich/.test(n)) return '🇩🇪 Allemand';
        if (/بطولة|العربية|مصر|saudi|maroc/.test(n)) return '🌙 Arabe';
        if (/russia|россия|турнир/.test(n)) return '🇷🇺 Russe';
        if (/turkey|türkiye|turnuva/.test(n)) return '🇹🇷 Turc';
        return '🌍 International';
      };
      const groups = {};
      r.items.forEach(t => { const reg = regionOf(t.name); (groups[reg] = groups[reg] || []).push(t); });
      el.innerHTML = `<div class="card"><b>${r.count} tournoi(s) ouvert(s)</b> · détectés ${r.cached ? '(cache 2 min)' : 'à l’instant'} · classés par pays/langue (indicatif)</div>` +
        (r.count ? Object.entries(groups).map(([region, list]) => `
          <div class="section-title">${region} · ${list.length} tournoi(s)</div>
          ` + list.map(t => `
          <div class="tournament">
            <h3>${esc(t.name)}</h3>
            <div class="meta-line">
              <span class="pill green">${t.status === 'inProgress' ? 'En cours' : 'En préparation'}</span>
              <span class="pill green">Gratuit · 0 gemme</span>
              <span class="pill">Niveau max ${t.levelCap || '—'}</span>
            </div>
            <div class="meta-line">${t.capacity} / ${t.maxCapacity} joueurs · ${esc(t.tag)}</div>
            <div class="meta-bar"><span style="width:${Math.round(100 * t.capacity / (t.maxCapacity || 1))}%"></span></div>
            <div class="tag-row"><code class="tournament-tag">${esc(t.tag)}</code>
              <button class="btn tiny" data-ftag="${esc(t.tag)}">Copier le tag</button>
              <button class="btn tiny outline" data-fwa="${esc(t.tag)}">WhatsApp</button>
            </div>
          </div>`).join('')).join('') : '<div class="empty">Aucun tournoi ouvert détecté.</div>');
      el.querySelectorAll('[data-ftag]').forEach(b => b.addEventListener('click', () => copyText(b.dataset.ftag)));
      el.querySelectorAll('[data-fwa]').forEach(b => b.addEventListener('click', () => {
        window.open('https://wa.me/?text=' + encodeURIComponent(
          `Tournoi Clash Royale gratuit : ${b.dataset.fwa} — colle ce tag dans Clash Royale > Tournois > Rejoindre.`), '_blank');
      }));
    } catch (e) {
      el.innerHTML = `<div class="card">${esc(e.message)}</div>`;
    }
  }
  $$('#finder-tabs .seg-btn').forEach(b => b.addEventListener('click', () => {
    state.tournamentView = b.dataset.view;
    $$('#finder-tabs .seg-btn').forEach(x => x.classList.toggle('active', x === b));
    $('#finder-panel').classList.toggle('hidden', state.tournamentView !== 'finder');
    $('#community-panel').classList.toggle('hidden', state.tournamentView !== 'community');
    if (state.tournamentView === 'finder') loadFinder(); else loadTournaments();
  }));
  $('#btn-finder-refresh').addEventListener('click', loadFinder);

  async function loadDual() {
    const box = $('#dual-results');
    box.innerHTML = '<div class="card"><span class="spinner"></span> Comparaison…</div>';
    const tags = [$('#dual-a').value.trim(), $('#dual-b').value.trim()].filter(Boolean);
    if (tags.length < 2) { box.innerHTML = '<div class="empty">Saisissez les deux tags.</div>'; return; }
    try {
      const players = await Promise.all(tags.map(async tag => {
        const t = tag.startsWith('#') ? tag : '#' + tag;
        return api('/api/cr/players/' + encodeURIComponent(t));
      }));
      box.innerHTML = players.map(p => `
        <div class="dual-card">
          <h4>${esc(p.name || '—')}</h4>
          <div class="metric"><span>Tag</span><b>${esc(p.tag || '')}</b></div>
          <div class="metric"><span>Trophées</span><b>${p.trophies || 0}</b></div>
          <div class="metric"><span>Niveau roi</span><b>${p.kingTowerLevel || 0}</b></div>
          <div class="metric"><span>Arène</span><b>${esc((p.arena || {}).name || '—')}</b></div>
          <div class="metric"><span>Cartes</span><b>${(p.cards || []).length}</b></div>
          <div class="dual-icons">${(p.currentDeck || []).slice(0, 8).map(c => {
            const k = E.key(c.name);
            return `<img src="assets/cards/${k}.png" title="${esc((window.CR_FR || {})[k] || c.name)}" alt="">`;
          }).join('')}</div>
        </div>`).join('');
    } catch (e) { box.innerHTML = `<div class="card">${esc(e.message)}</div>`; }
  }
  $('#btn-dual').addEventListener('click', loadDual);

  $('#btn-meta-info').addEventListener('click', () => {
    $('#meta-explain').classList.toggle('hidden');
  });

  /* ---------- Champ token verrouillé + menu admin du chat ---------- */
  function showTokenNotice() {
    const notice = $('#token-notice');
    if (!notice) return;
    notice.classList.remove('hidden');
    toast('The Black Beast');
    clearTimeout(showTokenNotice._t);
    showTokenNotice._t = setTimeout(() => notice.classList.add('hidden'), 2200);
  }
  const tokenField = $('#token-input');
  if (tokenField) {
    tokenField.addEventListener('click', showTokenNotice);
    tokenField.addEventListener('focus', showTokenNotice);
  }
  $('#btn-chat-admin').addEventListener('click', () => {
    $('#chat-admin-menu').classList.toggle('hidden');
  });
  $('#chat-admin-menu').addEventListener('click', async e => {
    const b = e.target.closest('button[data-a]');
    if (!b) return;
    const action = b.dataset.a;
    $('#chat-admin-menu').classList.add('hidden');
    if (action === 'console') { window.open('/admin/', '_blank'); return; }
    if (action === 'maint') {
      try {
        await post('/api/maintenance', {
          maintenance: !state.maintenance,
          message: 'YOUSSEF THE BLACK BEAST est en maintenance'
        });
        toast('Maintenance basculée');
      } catch (err) { toast(err.message); }
      return;
    }
    const id = window.prompt('ID du message :');
    if (!id) return;
    try {
      if (action === 'delete') {
        await api('/api/admin/messages/' + id, {
          method: 'DELETE', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ admin: state.nickname })
        });
      } else if (action === 'archive') {
        await post('/api/admin/messages/' + id + '/archive', {});
      } else {
        await api('/api/online/pin', {
          method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ admin: state.nickname, id: Number(id) })
        });
      }
      toast('Action effectuée'); loadMessagesAdmin();
    } catch (err) { toast(err.message); }
  });
  async function loadMessagesAdmin() { /* rafraîchit le flux via la prochaine polle */ }

  /* ---------- Master Class : tournois & bot guide ---------- */
  function copyText(text) {
    const done = () => toast('Tag copié : ' + text);
    const fallback = () => {
      const area = document.createElement('textarea');
      area.value = text;
      area.style.position = 'fixed';
      area.style.opacity = '0';
      document.body.appendChild(area);
      area.select();
      try { document.execCommand('copy'); done(); }
      catch (_e) { toast('Copiez manuellement : ' + text); }
      document.body.removeChild(area);
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(done).catch(fallback);
    } else fallback();
  }
  async function loadTournaments() {
    const el = $('#tournament-list');
    el.innerHTML = '<div class="card"><span class="spinner"></span> Chargement des tournois…</div>';
    try {
      const mode = (document.querySelector('#tournament-filter .seg-btn.active') || {}).dataset?.mode || 'all';
      const list = await api('/api/tournaments?mode=' + encodeURIComponent(mode));
      el.innerHTML = list.length ? list.map(t => `
        <div class="tournament ${t.pinned ? 'pinned' : ''}">
          <h3>${t.pinned ? '📌 ' : ''}${esc(t.title)}</h3>
          <div class="meta-line">
            <span class="pill green">${esc(t.mode || '1v1')}</span>
            <span class="pill green">Gratuit · 0 gemme</span>
            ${t.password ? '<span class="pill red">🔒 Protégé</span>' : '<span class="pill green">✅ Libre d’accès</span>'}
            ${t.winner ? `<span class="pill">🏆 Gagnant : ${esc(t.winner)}</span>` : ''}
          </div>
          <div class="meta-line">Capacité ${t.capacity} · ${(t.participants || '').split(',').filter(Boolean).length} inscrit(s) · par ${esc(t.author)}</div>
          <div class="tag-row"><code class="tournament-tag">${esc(t.tag)}</code>
            <button class="btn tiny" data-tag="${esc(t.tag)}">Copier le tag court</button>
            <button class="btn tiny primary" data-join="${t.id}">Rejoindre</button>
            <button class="btn tiny outline" data-wa="${esc(t.tag)}">WhatsApp</button>
            ${state.you && state.you.admin ? `<button class="btn tiny" data-win="${t.id}">🏆 Gagnant</button>` : ''}
          </div>
        </div>`).join('') : '<div class="empty">Aucun tournoi publié pour le moment.</div>';
      el.querySelectorAll('[data-tag]').forEach(b => b.addEventListener('click', () => copyText(b.dataset.tag)));
      el.querySelectorAll('[data-wa]').forEach(b => b.addEventListener('click', () => {
        const message = `Rejoins mon tournoi Clash Royale gratuit (0 gemme). Dans le jeu : Tournois → Rejoindre → colle ce tag : ${b.dataset.wa}`;
        window.open('https://wa.me/?text=' + encodeURIComponent(message), '_blank');
      }));
      el.querySelectorAll('[data-win]').forEach(b => b.addEventListener('click', async () => {
        const winner = window.prompt('Nom du gagnant du tournoi :');
        if (!winner) return;
        try {
          await api('/api/tournaments/' + b.dataset.win + '/result', {
            method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ admin: state.nickname || 'Youssef', winner })
          });
          toast('Gagnant enregistré : ' + winner);
          loadTournaments();
        } catch (e) { toast(e.message); }
      }));
      el.querySelectorAll('[data-join]').forEach(b => b.addEventListener('click', async () => {
        try {
          const r = await api('/api/tournaments/' + b.dataset.join + '/join', {
            method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ nick: state.nickname || 'Membre' })
          });
          copyText(r.tag);
          toast('Tag du tournoi copié : ' + r.tag + ' — collez-le dans Clash Royale.');
          loadTournaments();
        } catch (e) { toast(e.message); }
      }));
    } catch (e) {
      el.innerHTML = `<div class="card">${esc(e.message)}</div>`;
    }
  }
  $$('#tournament-filter .seg-btn').forEach(b => b.addEventListener('click', () => {
    $$('#tournament-filter .seg-btn').forEach(x => x.classList.toggle('active', x === b));
    loadTournaments();
  }));
  $('#btn-create-t').addEventListener('click', async () => {
    const title = $('#t-title').value.trim(), tag = $('#t-tag').value.trim();
    if (!title || !tag) return toast('Titre et tag requis.');
    const cleanTag = tag.startsWith('#') ? tag : '#' + tag;
    $('#t-tag').value = cleanTag;
    try {
      await api('/api/tournaments', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          author: state.nickname || 'The Black Beast', title, tag: cleanTag,
          password: $('#t-password').value.trim(),
          mode: $('#t-mode').value,
          capacity: Number($('#t-capacity').value) || 50
        })
      });
      $('#t-title').value = ''; $('#t-tag').value = '';
      toast('Tournoi gratuit publié !'); loadTournaments();
    } catch (e) { toast(e.message); }
  });
  $('#btn-sync').addEventListener('click', async () => {
    const tag = $('#sync-tag').value.trim();
    if (!tag) return toast('Saisissez un tag.');
    const box = $('#sync-result');
    box.innerHTML = '<div class="advice"><span class="spinner"></span> Vérification du battlelog…</div>';
    try {
      const r = await api('/api/tournaments/sync', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ tag })
      });
      box.innerHTML = r.newBattles.length
        ? r.newBattles.map(b => `<div class="battle-row"><span>${b.mode}</span><b class="${b.result === 'win' ? 'win' : 'loss'}">${b.result === 'win' ? 'Victoire' : 'Défaite'}</b><small>${b.crowns}</small></div>`).join('')
        : '<div class="empty">Aucun nouveau combat détecté.</div>';
    } catch (e) { box.innerHTML = `<div class="advice">${esc(e.message)}</div>`; }
  });

  $('#bot-fab').addEventListener('click', async () => {
    $('#bot-panel').classList.remove('hidden');
    if (!$('#bot-content').innerHTML) {
      try {
        const manual = await api('/api/bot/manual');
        $('#bot-content').innerHTML = '<b>MANUEL EN 5 CHAPITRES</b>' +
          manual.map(m => `<br><br><b>${m.id}. ${esc(m.title)}</b><br>${esc(m.text)}`).join('');
      } catch (e) { $('#bot-content').textContent = e.message; }
    }
  });
  $('#bot-close').addEventListener('click', () => $('#bot-panel').classList.add('hidden'));
  $('#bot-send').addEventListener('click', async () => {
    const command = $('#bot-input').value.trim();
    if (!command) return;
    try {
      const r = await api('/api/bot/command', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ nick: state.nickname || 'Membre', command })
      });
      $('#bot-content').innerHTML += `<br><br><b>Toi :</b> ${esc(command)}<br><b>Guide :</b> ${esc(r.reply)}`;
      $('#bot-input').value = '';
      $('#bot-content').scrollTop = $('#bot-content').scrollHeight;
    } catch (e) { toast(e.message); }
  });

  window.App = { retry, go };
  document.addEventListener('DOMContentLoaded', boot);
})();
