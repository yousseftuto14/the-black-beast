/* Module Decks — extrait de app.js pour isolation.
   Dépend de window.App (core) : state, $, $$, D, E, toast, esc, splitList, setHTML, native, serverBase. */
(function () {
  'use strict';
  const App = window.App;
  if (!App) { console.error('decks.js: window.App manquant'); return; }
  const { state, $, $$, D, E, toast, esc, splitList, setHTML, native, serverBase, normalizeTag } = App;

  /* ---------- cardMeta / deckCardInfo ---------- */
  function cardMeta(key) {
    const cat = (D.catalog || []).find(c => E.key(c.name) === key) || {};
    const owned = ((state.analyzedCards && state.analyzedCards.length ? state.analyzedCards : (D.player && D.player.cards) || [])).find(c => E.key(c.name) === key) || {};
    return {
      elixir: E.elixir(key),
      level: owned.level || 0,
      id: cat.id || 0,
      rarity: cat.rarity || '',
      type: E.isSpell(key) ? 'spell' : E.isBuilding(key) ? 'building' : 'troop'
    };
  }
  function deckCardInfo(k) {
    const form = /_evo$/.test(k) ? 'Évolution' : /_hero$/.test(k) ? 'Héros' : 'Normal';
    const base = E.baseKey(k);
    const cat = (D.catalog || []).find(c => E.key(c.name) === base) || {};
    const fr = (window.CR_FR || {})[base] || cat.name || base;
    const prefix = form === 'Évolution' ? 'EVO' : form === 'Héros' ? 'HER' : 'CRD';
    return {
      k, base, form, cat,
      label: fr + (form === 'Normal' ? '' : ' ' + form),
      code: prefix + '-' + String(cat.id || '0000'),
      elixir: E.elixir(base),
      rarity: cat.rarity || '',
      roles: (E.rule(base).r || []).slice(),
      archetypes: (E.rule(base).a || []).slice()
    };
  }

  /* ---------- Assistant de deck (Wizard) ---------- */
  function wizardSpecialForms(keys) {
    const icons = window.CR_ICONS || [];
    const forms = [];
    keys.forEach(k => {
      const ic = icons.find(x => x.key === k);
      if (ic && ic.evo) forms.push({ base: k, key: k + '_evo', form: 'Évolution' });
      if (ic && ic.hero) forms.push({ base: k, key: k + '_hero', form: 'Héros' });
    });
    let evo = 0, hero = 0, total = 0;
    const chosen = [];
    forms.forEach(f => {
      if (total >= 3) return;
      if (f.form === 'Évolution' && evo < 2) { chosen.push(f); evo++; total++; }
      else if (f.form === 'Héros' && hero < 2) { chosen.push(f); hero++; total++; }
    });
    return chosen;
  }
  function renderAutoDecks() {
    const box = $('#auto-decks');
    if (!box) return;
    const locked = state.deckBuild || [];
    if (!locked.length) { box.innerHTML = ''; return; }
    const decks = state.wizard || [];
    box.innerHTML = '<div class="auto-head"><span>✨ Decks complets proposés — ' + locked.length + ' carte(s) verrouillée(s)</span><span>8 cartes</span></div>' +
      decks.map(d => {
        const link = deckLinkFor(d.cards);
        return `<div class="auto-deck">
          <div class="auto-deck-head"><b>${esc(d.name)}</b><small>${d.avg.toFixed(1)} el · ${d.score}/100</small></div>
          <div class="auto-cards">${d.cards.map(c => {
            const isLocked = locked.some(k => E.baseKey(k) === E.baseKey(c.key));
            return `<div class="auto-card"><img class="${isLocked ? 'locked-card' : ''}" src="assets/cards/${c.key}.png" alt="${esc(frName(c.key))}"><span>${esc(frName(c.key))}</span></div>`;
          }).join('')}</div>
          <a href="${link}" target="_blank" rel="noopener">Ouvrir ce deck dans Clash Royale</a>
        </div>`;
      }).join('');
  }
  function refreshDeckSuggestions() {
    renderPicker();
    renderDeckBuilder();
    if (state.deckBuild.length) { buildWizard(); renderAutoDecks(); }
    else { state.wizard = []; renderAutoDecks(); renderWizard(); }
  }

  function buildWizard() {
    const catalog = D.catalog || [];
    const baseOwned = (state.analyzedCards && state.analyzedCards.length) ? state.analyzedCards : ((D.player && D.player.cards) || []);
    const owned = baseOwned.map(c => {
      const k = E.key(c.name || c.key);
      const cl = (state.communityLevels || {})[k];
      const lvl = Math.max(c.level || 1, (cl && cl.level) || 0);
      return Object.assign({}, c, { level: lvl });
    });
    const excluded = new Set(Array.from(state.excluded).map(k => E.baseKey(k)));
    const locked = state.deckBuild.map(k => E.baseKey(k));
    const pool = catalog.map(c => {
      const k = E.key(c.name);
      const p = owned.find(x => E.key(x.name) === k) || {};
      const rule = E.rule(k);
      return {
        key: k, name: (window.CR_FR || {})[k] || c.name, id: c.id,
        elixir: E.elixir(k), level: p.level || c.maxLevel || 16,
        maxLevel: c.maxLevel || 16, roles: (rule.r || []).slice(),
        archs: (rule.a || []).slice(), syn: (rule.s || []).slice()
      };
    }).filter(c => !excluded.has(c.key));
    if (pool.length < 8) { state.wizard = []; toast('Pas assez de cartes disponibles.'); renderWizard(); return; }

    state.wizSeed = (state.wizSeed || 0) + 1;
    const byKey = {};
    pool.forEach(c => { byKey[c.key] = c; });
    const lockedCards = locked.map(k => byKey[k]).filter(Boolean);
    const wcs = pool.filter(c => E.isWC(c.key) && !locked.includes(c.key));

    const archs = [], archLabels = {};
    wcs.forEach(c => c.archs.forEach(a => {
      const label = E.archLabel(a);
      if (!(label in archLabels)) { archLabels[label] = a; archs.push(a); }
    }));
    const picked = [];
    const usedLabels = new Set();
    for (let i = 0; i < 3 && wcs.length; i++) {
      let wc = null;
      for (let d = 0; d < archs.length && !wc; d++) {
        const a = archs[(state.wizSeed + i + d) % archs.length];
        const label = E.archLabel(a);
        if (usedLabels.has(label)) continue;
        const candidates = wcs.filter(c => c.archs.indexOf(a) >= 0 && picked.indexOf(c) < 0);
        if (candidates.length) { wc = candidates[0]; usedLabels.add(label); }
      }
      if (!wc) wc = wcs.find(c => picked.indexOf(c) < 0 && !usedLabels.has(E.archLabel(c.archs[0] || '')));
      if (!wc) break;
      picked.push(wc);
    }

    state.wizard = picked.map((wc, wi) => {
      let seed = 7919 + state.wizSeed * 104729 + wi * 15485863;
      const rand = () => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; };
      const chosen = {};
      const add = c => { if (c && !chosen[c.key] && Object.keys(chosen).length < 8) { chosen[c.key] = c; } };
      lockedCards.forEach(add);
      add(wc);
      wc.syn.forEach(k => add(byKey[k]));
      const need = role => !Object.keys(chosen).some(k => chosen[k].roles.indexOf(role) >= 0);
      const score = c => {
        let s = (c.level / Math.max(1, c.maxLevel)) * 18 + rand() * 26;
        ['air_defense', 'defense', 'spell', 'support', 'cycle', 'splash'].forEach(r => {
          if (c.roles.indexOf(r) >= 0) s += need(r) ? 16 : 2;
        });
        if (c.archs.some(a => wc.archs.indexOf(a) >= 0)) s += 8;
        if (c.syn.some(k => chosen[k])) s += 10;
        if (E.isWC(c.key)) s -= 30;
        const avg = Object.keys(chosen).reduce((t, k) => t + chosen[k].elixir, 0) / Math.max(1, Object.keys(chosen).length);
        if (avg > 3.6 && c.elixir <= 3) s += 8;
        if (avg < 2.8 && c.elixir >= 4) s += 6;
        return s;
      };
      while (Object.keys(chosen).length < 8) {
        const candidates = pool.filter(c => !chosen[c.key] && !E.isWC(c.key));
        if (!candidates.length) break;
        candidates.sort((a, b) => score(b) - score(a));
        add(candidates[0]);
      }
      const cards = Object.keys(chosen).map(k => chosen[k]);
      const avg = cards.reduce((s, c) => s + c.elixir, 0) / cards.length;
      const pairs = E.synergyPairs(cards.map(c => c.key));
      const STRATS = ['Beatdown', 'Cycle rapide', 'Contrôle', 'Siège', 'Bridge spam', 'Miner chip'];
      const arch = wc.archs[0] || 'control';
      const strat = STRATS[(wi + state.wizSeed) % STRATS.length];
      return {
        name: strat + ' · ' + wc.name,
        cards: cards.map(c => ({ key: c.key, name: c.name })),
        avg, score: Math.max(40, Math.min(99, 62 + pairs.length * 6 + (avg >= 2.8 && avg <= 3.8 ? 12 : 0))),
        plan: strat + ' avec ' + wc.name + ' comme win condition. Défendez à bas coût, conservez vos sorts pour dégager les défenseurs, puis relancez ' + wc.name + '.'
      };
    });
    state.wizardIndex = 0;
    renderWizard();
  }
  function renderWizard() {
    const box = $('#wizard-suggestions');
    if (!box) return;
    if (!state.wizard.length) {
      box.innerHTML = '<div class="deck-empty">Aucune suggestion. Verrouillez quelques cartes puis réessayez.</div>';
      return;
    }
    const s = state.wizard[state.wizardIndex];
    const keys = s.cards.map(c => c.key);
    const special = wizardSpecialForms(keys);
    const finalKeys = keys.map(k => {
      const f = special.find(x => x.base === k);
      return f ? f.key : k;
    });
    const cardsHtml = finalKeys.map(k => {
      const info = deckCardInfo(k);
      return `<div class="wiz-tile" title="${esc(info.label)} — ${esc(info.code)}">
        <img src="assets/cards/${k}.png" alt="${esc(info.label)}" onerror="this.style.display='none'">
        <span>${esc(info.label)}</span></div>`;
    }).join('');
    box.innerHTML = `<div class="wiz-card">
      <div class="wiz-head"><b>${esc(s.name)}</b><span>${s.avg.toFixed(1)} el · ${s.score}/100</span></div>
      <div class="wiz-special">${special.length ? special.map(f => `<span>${f.form === 'Évolution' ? '🟣' : '🟡'} ${esc(deckCardInfo(f.key).label)}</span>`).join('') : '<span>Aucune forme spéciale</span>'}</div>
      <div class="wiz-cards">${cardsHtml}</div>
      <div class="wiz-plan">${esc(s.plan || 'Deck équilibré : cyclez vers votre win condition.')}</div>
      <div class="wiz-actions">
        <button data-wiz="prev">◀</button><span>${state.wizardIndex + 1} / ${state.wizard.length}</span><button data-wiz="next">▶</button>
        <button class="btn tiny primary" data-wiz="use">Utiliser ce deck</button>
      </div>
    </div>`;
    box.querySelectorAll('[data-wiz]').forEach(b => b.addEventListener('click', () => {
      const action = b.dataset.wiz;
      if (action === 'prev') state.wizardIndex = (state.wizardIndex - 1 + state.wizard.length) % state.wizard.length;
      else if (action === 'next') state.wizardIndex = (state.wizardIndex + 1) % state.wizard.length;
      else if (action === 'use') {
        state.deckBuild = finalKeys.slice(0, 8);
        refreshDeckSuggestions();
        toast('Deck chargé dans votre création.');
      }
      renderWizard();
    }));
  }
  const wizBtn = $('#wiz-generate');
  if (wizBtn) wizBtn.addEventListener('click', buildWizard);
  buildWizard();

  function radarSvg(values, labels) {
    const cx = 70, cy = 64, R = 44, n = values.length;
    const pt = (i, r) => {
      const a = (-90 + i * 360 / n) * Math.PI / 180;
      return [(cx + Math.cos(a) * r).toFixed(1), (cy + Math.sin(a) * r).toFixed(1)];
    };
    const rings = [0.34, 0.67, 1].map(k =>
      `<polygon points="${values.map((_, i) => pt(i, R * k).join(',')).join(' ')}" fill="none" stroke="rgba(169,118,5,.28)" stroke-width="1"/>`).join('');
    const axes = values.map((_, i) => {
      const p = pt(i, R);
      return `<line x1="${cx}" y1="${cy}" x2="${p[0]}" y2="${p[1]}" stroke="rgba(169,118,5,.22)" stroke-width="1"/>`;
    }).join('');
    const shape = `<polygon points="${values.map((v, i) => pt(i, R * Math.max(0.06, v / 100)).join(',')).join(' ')}" fill="rgba(217,169,60,.30)" stroke="#a97605" stroke-width="2"/>`;
    const dots = values.map((v, i) => {
      const p = pt(i, R * Math.max(0.06, v / 100));
      return `<circle cx="${p[0]}" cy="${p[1]}" r="2.6" fill="#a97605"/>`;
    }).join('');
    const texts = labels.map((l, i) => {
      const p = pt(i, R + 15);
      return `<text x="${p[0]}" y="${p[1]}" font-size="8" fill="#5c7a99" text-anchor="middle">${esc(l)}</text>`;
    }).join('');
    return `<svg viewBox="0 0 140 130" style="width:100%;max-width:190px;display:block;margin:0 auto">${rings}${axes}${shape}${dots}${texts}</svg>`;
  }

  function addToDeck(k) {
    if (state.deckBuild.indexOf(k) >= 0) return true;
    if (state.deckBuild.length >= 8) { toast('Deck complet : 8 cartes maximum.'); return false; }
    const evos = state.deckBuild.filter(x => /_evo$/.test(x)).length;
    const heroes = state.deckBuild.filter(x => /_hero$/.test(x)).length;
    if (/_evo$/.test(k) && evos >= 2) { toast('Maximum 2 évolutions par deck (règle officielle).'); return false; }
    if (/_hero$/.test(k) && heroes >= 2) { toast('Maximum 2 héros par deck (règle officielle).'); return false; }
    if ((/_evo$/.test(k) || /_hero$/.test(k)) && evos + heroes >= 3) {
      toast('Maximum 3 cartes spéciales par deck.'); return false;
    }
    state.deckBuild.push(k);
    return true;
  }

  function renderDeckBuilder() {
    const box = $('#deck-builder'), out = $('#deck-analysis');
    if (!box || !out) return;
    const cards = state.deckBuild.map(deckCardInfo);
    const limits = $('#deck-limits');
    if (limits) {
      const e = cards.filter(c => c.form === 'Évolution').length;
      const h = cards.filter(c => c.form === 'Héros').length;
      limits.innerHTML = `<span class="${e >= 2 ? 'full' : ''}">Évolutions ${e}/2</span>` +
        `<span class="${h >= 2 ? 'full' : ''}">Héros ${h}/2</span>` +
        `<span class="${e + h >= 3 ? 'full' : ''}">Spéciaux ${e + h}/3</span>`;
    }
    const slots = [];
    for (let i = 0; i < 8; i++) slots.push(cards[i] || null);
    box.innerHTML = slots.map((c, i) => c ? `
      <div class="deck-cell" data-k="${esc(c.k)}" title="${esc(c.label)} — ${esc(c.code)} — cliquer pour retirer">
        <img src="assets/cards/${c.k}.png" alt="${esc(c.label)}" onerror="this.style.display='none'">
        <b class="cell-name">${esc(c.label)}</b>
      </div>` : `<div class="deck-cell empty" title="Case vide"></div>`).join('');

    if (!cards.length) { out.innerHTML = ''; return; }
    if (cards.length === 1) {
      out.innerHTML = `<div class="deck-score"><span class="ds-grade">1</span><div><b>${esc(cards[0].label)}</b><br><small>Ajoutez une deuxième carte pour révéler les synergies et l'équilibre.</small></div></div>`;
      return;
    }
    const bases = cards.map(c => c.base);
    const pairs = E.synergyPairs(bases);
    const roles = new Set();
    cards.forEach(c => c.roles.forEach(r => roles.add(r)));
    const avg = cards.reduce((s, c) => s + c.elixir, 0) / cards.length;
    const attack = cards.filter(c => c.roles.some(r => ['win_condition', 'tank', 'chip', 'support'].indexOf(r) >= 0)).length;
    const defense = cards.filter(c => c.roles.some(r => ['defense', 'building', 'air_defense', 'spell'].indexOf(r) >= 0)).length;
    let score = 58 + Math.min(20, pairs.length * 9);
    if (roles.has('win_condition')) score += 9;
    if (roles.has('spell')) score += 6;
    if (roles.has('air_defense')) score += 6;
    if (roles.has('defense')) score += 4;
    score += avg <= 3.6 ? 7 : avg <= 4.2 ? 3 : -5;
    if (cards.some(c => c.form !== 'Normal')) score += 4;
    score = Math.max(0, Math.min(100, score));
    const grade = score >= 85 ? 'A' : score >= 72 ? 'B' : score >= 58 ? 'C' : 'D';
    const advice = [];
    if (!roles.has('win_condition')) advice.push('Ajoutez une win condition pour donner un objectif clair à ce deck.');
    if (!roles.has('spell')) advice.push('Un sort (Boule de feu, La bûche, Zap) sécurise vos échanges.');
    if (!roles.has('air_defense')) advice.push('Prévoyez une défense anti-air (Mousquetaire, Archers, Bats).');
    if (avg >= 4.3) advice.push('Courbe élevée : une carte à 1-2 élixir accélérera votre cycle.');
    if (!advice.length) advice.push('Association solide : les rôles se complètent et la courbe est fluide.');

    const syn = pairs.length ? pairs.map(([a, b]) => {
      const ca = deckCardInfo(a), cb = deckCardInfo(b);
      const shared = ca.archetypes.filter(x => cb.archetypes.indexOf(x) >= 0);
      const why = shared.length ? 'même archétype ' + E.archLabel(shared[0])
        : 'rôles complémentaires (' + (ca.roles[0] || 'soutien') + ' + ' + (cb.roles[0] || 'soutien') + ')';
      return `<div class="synergy-row">⚡ <b>${esc(ca.label)}</b> + <b>${esc(cb.label)}</b> — ${esc(why)}</div>`;
    }).join('') : '<div class="synergy-row">Aucune paire de synergie directe : complétez avec une carte de soutien.</div>';

    const curve = [1, 2, 3, 4, 5, 6, 7, 8].map(n => {
      const count = cards.filter(c => c.elixir === n).length;
      return `<div class="curve-col"><i style="height:${Math.min(100, count * 30)}%"></i><small>${n}</small></div>`;
    }).join('');

    const cheap = cards.filter(c => c.elixir <= 2).length;
    const mid = cards.filter(c => c.elixir >= 3 && c.elixir <= 4).length;
    const heavy = cards.filter(c => c.elixir >= 5).length;
    const ideal = avg >= 2.8 && avg <= 3.6 && cheap >= 2 && heavy <= 2;
    const curveNote = ideal
      ? 'Courbe idéale : assez de cartes légères pour tourner vite, avec un haut de courbe maîtrisé.'
      : cheap < 2
        ? 'Il manque des cartes à 1-2 élixir : ajoutez-en deux pour accélérer le cycle et défendre les petits pushes.'
        : heavy > 2
          ? 'Trop de cartes lourdes (5+ élixir) : retirez-en une pour éviter les moments de vide.'
          : avg > 3.6
            ? 'Coût moyen élevé : visez 3,0 à 3,5 élixir pour un deck fluide et réactif.'
            : 'Coût moyen bas : ajoutez une carte lourde pour conclure vos attaques.';
    advice.push(curveNote);

    const atk = Math.round(attack / cards.length * 100);
    const def = Math.round(defense / cards.length * 100);
    const cyc = Math.max(0, Math.min(100, Math.round((5 - avg) / 4 * 100)));
    const airPct = Math.round(cards.filter(c => c.roles.indexOf('air_defense') >= 0).length / cards.length * 100);
    const synPct = Math.min(100, Math.round(pairs.length / Math.max(1, cards.length * (cards.length - 1) / 2) * 220));
    const radar = radarSvg([atk, def, cyc, airPct, synPct], ['Attaque', 'Défense', 'Cycle', 'Anti-air', 'Synergie']);
    const forces = [], faiblesses = [];
    if (roles.has('win_condition')) forces.push('Objectif clair'); else faiblesses.push('Pas de win condition');
    if (roles.has('spell')) forces.push('Sort disponible'); else faiblesses.push('Aucun sort');
    if (roles.has('air_defense')) forces.push('Anti-air couvert'); else faiblesses.push('Anti-air absent');
    if (pairs.length) forces.push(`${pairs.length} synergie(s)`);
    if (avg <= 3.6) forces.push('Cycle fluide'); else faiblesses.push('Coût moyen élevé');
    const usage = cards.map(c => {
      const main = c.roles[0] || 'support';
      const when = main === 'win_condition' ? 'jouez pour prendre la tour'
        : main === 'defense' || main === 'building' ? 'gardez pour défendre'
        : main === 'spell' ? 'utilisez pour dégager les défenseurs'
        : main === 'air_defense' ? 'gardez contre les troupes aériennes'
        : 'jouez en soutien';
      const lvl = cardMeta(c.k).level || 16;
      return `<div class="advice"><i>🃏</i><b>${esc(c.label)}</b> · niv ${lvl}/16 — ${esc(when)} (${esc(c.code)})</div>`;
    }).join('');

    out.innerHTML = `
      <div class="deck-score"><span class="ds-grade grade-${grade}">${grade}</span>
        <div><b>Équilibre ${score >= 72 ? 'excellent' : score >= 58 ? 'bon' : 'à renforcer'} — ${score}/100</b><br>
        <small>${cards.length} cartes · ${avg.toFixed(2)} élixir en moyenne · ${attack} attaque / ${defense} défense</small></div></div>
      <div class="section-title">PROFIL DU DECK</div><div class="radar-wrap">${radar}</div>
      <div class="profile-list">${forces.map(f => `<span class="good">✓ ${esc(f)}</span>`).join('')}${faiblesses.map(f => `<span class="bad">! ${esc(f)}</span>`).join('')}</div>
      <div class="section-title">SYNERGIES</div>${syn}
      <div class="section-title">COURBE D'ÉLIXIR</div><div class="deck-curve">${curve}</div>
      <div class="curve-legend"><span>${cheap} légères (1-2)</span><span>${mid} cœur (3-4)</span><span>${heavy} lourdes (5+)</span></div>
      <div class="curve-note">${esc(curveNote)}</div>
      <div class="section-title">QUAND JOUER CHAQUE CARTE</div>${usage}
      <div class="section-title">POUR UN ÉQUILIBRE PARFAIT</div>
      ${advice.map(a => `<div class="advice"><i>✦</i>${esc(a)}</div>`).join('')}`;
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
    const _evos = state.deckBuild.filter(x => /_evo$/.test(x)).length;
    const _heroes = state.deckBuild.filter(x => /_hero$/.test(x)).length;
    const _full = state.deckBuild.length >= 8;
    el.innerHTML = filtered.map(t => {
      const order = state.deckBuild.indexOf(t.k);
      // Carte non ajoutable si la limite officielle est atteinte (modes Construire et Verrouiller).
      let disabled = false;
      if ((state.pickMode === 'build' || state.pickMode === 'lock') && order < 0 && !state.locked.has(t.k)) {
        if (_full) disabled = true;
        else if (/_evo$/.test(t.k) && _evos >= 2) disabled = true;
        else if (/_hero$/.test(t.k) && _heroes >= 2) disabled = true;
        else if ((/_evo$/.test(t.k) || /_hero$/.test(t.k)) && _evos + _heroes >= 3) disabled = true;
      }
      return `
      <div class="pick-card ${state.locked.has(t.k) ? 'locked' : ''} ${state.excluded.has(t.k) ? 'excluded' : ''} ${order >= 0 ? 'selected' : ''} ${disabled ? 'disabled' : ''}"
           data-k="${t.k}" title="${esc(t.label)}${order >= 0 ? ' — Sélectionné n°' + (order + 1) : (disabled ? ' — Limite atteinte (règle officielle)' : '')}">
        ${order >= 0 ? `<span class="pick-order">${order + 1}</span>` : ''}
        ${t.badge ? `<span class="variant ${t.badge === 'ÉVO' ? 'evo' : 'hero'}">${t.badge}</span>` : ''}
        <img src="assets/cards/${t.img}" alt="${esc(t.label)}" onerror="this.style.display='none'">
        <span>${esc(t.label)}</span>
        <small class="pick-meta">${t.meta.elixir} el · niv ${t.meta.level}</small>
      </div>`;
    }).join('');
    $('#pick-hint').textContent = state.pickMode === 'lock'
      ? `${state.locked.size} verrouillée(s) · cliquez pour verrouiller`
      : `${state.excluded.size} exclue(s) · cliquez pour exclure`;
  }
  function syncPicks() {
    $('#lock-input').value = Array.from(state.locked).join(', ');
    $('#exclude-input').value = Array.from(state.excluded).join(', ');
    renderPicker();
  }
  $$('.seg-btn[data-pick]').forEach(btn => btn.addEventListener('click', () => {
    state.pickMode = btn.dataset.pick;
    $$('.seg-btn[data-pick]').forEach(b => b.classList.toggle('active', b === btn));
    renderPicker();
    renderDeckBuilder();
  }));
  const applyDeckLayout = () => {
    const box = $('#deck-builder');
    if (!box) return;
    const layout = localStorage.getItem('cr_deck_layout') || 'horizontal';
    box.classList.toggle('vertical', layout === 'vertical');
    $$('[data-deck-layout]').forEach(b => b.classList.toggle('active', b.dataset.deckLayout === layout));
  };
  $$('[data-deck-layout]').forEach(b => b.addEventListener('click', () => {
    localStorage.setItem('cr_deck_layout', b.dataset.deckLayout);
    applyDeckLayout();
  }));
  applyDeckLayout();

  $('#deck-builder').addEventListener('click', e => {
    const slot = e.target.closest('.deck-cell[data-k]');
    if (!slot) return;
    const at = state.deckBuild.indexOf(slot.dataset.k);
    if (at >= 0) state.deckBuild.splice(at, 1);
    renderDeckBuilder();
  });
  $('#lock-input').addEventListener('change', () => {
    state.locked = new Set(splitList($('#lock-input').value));
    renderPicker();
  });
  $('#exclude-input').addEventListener('change', () => {
    state.excluded = new Set(splitList($('#exclude-input').value));
    renderPicker();
  });

  function linkForKeys(keys) {
    const ids = keys.map(k => (D.catalog || []).find(x => E.baseKey(E.key(x.name)) === E.baseKey(k)))
      .filter(Boolean).map(x => x.id);
    return 'https://link.clashroyale.com/deck/fr?deck=' + ids.join(';');
  }
  function renderStrategyGuide() {
    const el = $('#strategy-guide');
    if (!el) return;
    const all = window.STRATEGY_GUIDE || {};
    const openKey = $('#strategy-select').value || 'cycle';
    const fr = k => {
      const base = E.baseKey(k);
      const name = (window.CR_FR || {})[k] || (window.CR_FR || {})[base] || base.replace(/_/g, ' ');
      if (/_evo$/.test(k)) return name + ' Évolution';
      if (/_hero$/.test(k)) return name + ' Héros';
      return name;
    };
    const icons = cards => cards.map(k =>
      `<div class="strat-icon"><img src="assets/cards/${k}.png" alt="${esc(fr(k))}" loading="lazy"><span>${esc(fr(k))}</span></div>`).join('');
    el.innerHTML = Object.entries(all).map(([key, g], idx) => `
      <details class="strat-item" ${key === openKey ? 'open' : ''}>
        <summary><span class="strat-num">${idx + 1}</span><b>${esc(g.label)}</b>
          <span class="strat-count">8 decks</span><span class="strat-chev">▾</span></summary>
        <div class="strat-body">
          <p><b>Principe :</b> ${esc(g.principle)}</p>
          <p><b>Pourquoi :</b> ${esc(g.why)} — <b>Synergie :</b> ${esc(g.synergy)}</p>
          <div class="attack-box"><b>⚔️ COMMENT ATTAQUER</b><p>${esc(g.attack || '')}</p></div>
          <div class="strat-decks">${(g.decks || [g.example]).map((d, i) => {
            const link = linkForKeys(d);
            return `
            <div class="strat-deck">
              <div class="strat-deck-head"><span>Deck ${i + 1}</span><small>${esc(d.map(fr).join(' · '))}</small></div>
              <div class="strat-icons">${icons(d)}</div>
              <div class="strat-deck-actions">
                <a href="${link}" target="_blank" rel="noopener">Ouvrir dans Clash Royale</a>
                <button data-copy-strat="${link}">Copier le lien</button>
              </div>
            </div>`;
          }).join('')}</div>
        </div>
      </details>`).join('');
  }
  $('#strategy-select').addEventListener('change', renderStrategyGuide);
  const stratGuide = $('#strategy-guide');
  if (stratGuide) stratGuide.addEventListener('click', async e => {
    const b = e.target.closest('[data-copy-strat]');
    if (!b) return;
    try { await navigator.clipboard.writeText(b.dataset.copyStrat); toast('Lien du deck copié.'); }
    catch (err) { window.prompt('Copiez le lien :', b.dataset.copyStrat); }
  });

  function iconFor(c) {
    const info = (window.CR_ICONS || []).find(x => x.key === c.key) || {};
    if (state.locked.has(c.key + '_hero') && info.hero) return `${c.key}_hero.png`;
    if (c.evo && info.evo) return `${c.key}_evo.png`;
    return `${c.key}.png`;
  }
  const frName = k => {
    const base = E.baseKey(k);
    const name = (window.CR_FR || {})[k] || (window.CR_FR || {})[base] ||
      String(base).replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase());
    if (/_evo$/.test(k)) return name + ' Évolution';
    if (/_hero$/.test(k)) return name + ' Héros';
    return name;
  };
  function deckLinkFor(cards) {
    const ids = cards.map(c => (D.catalog || []).find(x => E.baseKey(E.key(x.name)) === E.baseKey(c.key)))
      .filter(Boolean).map(x => x.id);
    return 'https://link.clashroyale.com/deck/fr?deck=' + ids.join(';');
  }
  function renderGenerated() {
    const box = $('#decks-results');
    if (!box) return;
    const decks = state.generated || [];
    if (!decks.length) { box.innerHTML = ''; return; }
    box.innerHTML = decks.map((d, i) => {
      const sorted = d.cards.slice().sort((a, b) => E.elixir(a.key) - E.elixir(b.key));
      const link = deckLinkFor(d.cards);
      const avg = d.cards.reduce((s, c) => s + E.elixir(c.key), 0) / d.cards.length;
      const curve = [1, 2, 3, 4, 5, 6, 7, 8].map(n =>
        `<span style="height:${Math.max(5, sorted.filter(x => E.elixir(x.key) === n).length * 20)}px"></span>`).join('');
      return `<div class="deck-card pro">
        <div class="deck-hero">
          <div class="deck-rank">${i + 1}</div>
          <div class="deck-title"><b>${esc(d.name)}</b><small>${d.cards.length} cartes · ${avg.toFixed(2)} élixir moyen</small></div>
          <div class="deck-grade">${d.score}<small>/100</small></div>
          <button class="btn tiny danger" data-del-deck="${i}" title="Supprimer ce deck">✕</button>
        </div>
        <div class="deck-cards-grid">${sorted.map(c => `
          <div class="dc" data-swap="${i}|${d.cards.indexOf(c)}" title="Cliquer pour remplacer ${esc(frName(c.key))}">
            <img src="assets/cards/${iconFor(c)}" alt="${esc(frName(c.key))}" onerror="this.src='assets/cards/${c.key}.png';this.onerror=null">
            <span>${E.elixir(c.key)}</span><b>${esc(frName(c.key))}</b></div>`).join('')}</div>
        <div class="deck-curve">${curve}</div>
        <p class="deck-plan">${esc(d.plan)}</p>
        <details class="deck-details"><summary>📋 Détails, synergies et conseils</summary>
          <div class="deck-section">SYNERGIES</div>
          ${(d.synergies || []).map(s => `<div class="advice"><i class="pill green">+</i>${esc(s)}</div>`).join('')}
          <div class="deck-section">FAIBLESSES</div>
          ${(d.weaknesses || []).map(s => `<div class="advice"><i class="pill red">!</i>${esc(s)}</div>`).join('')}
          <div class="deck-section">JUSTIFICATION DES 8 CARTES</div>
          ${(d.detailed || []).map(s => `<div class="advice"><i>·</i>${esc(s)}</div>`).join('')}
        </details>
        <div class="deck-actions">
          <button class="btn tiny primary" data-deeplink="${link}">Ouvrir dans Clash Royale</button>
          <button class="btn tiny" data-copy-deck="${link}">Copier le lien</button>
          <img class="deck-qr" src="${serverBase()}/api/deck/qr?url=${encodeURIComponent(link)}" alt="QR code du deck">
        </div>
      </div>`;
    }).join('');
    box.querySelectorAll('[data-del-deck]').forEach(b => b.addEventListener('click', () => {
      state.generated.splice(Number(b.dataset.delDeck), 1);
      renderGenerated();
      toast('Deck supprimé.');
    }));
    box.querySelectorAll('[data-deeplink]').forEach(b => b.addEventListener('click', () => window.open(b.dataset.deeplink, '_blank')));
    box.querySelectorAll('[data-copy-deck]').forEach(b => b.addEventListener('click', async () => {
      try { await navigator.clipboard.writeText(b.dataset.copyDeck); toast('Lien du deck copié.'); }
      catch (e) { window.prompt('Copiez le lien :', b.dataset.copyDeck); }
    }));
    box.querySelectorAll('[data-swap]').forEach(b => b.addEventListener('click', () => {
      const parts = b.dataset.swap.split('|');
      openSwap(Number(parts[0]), Number(parts[1]));
    }));
  }
  function openSwap(di, ci) {
    const modal = $('#swap-modal');
    if (!modal) return;
    state.swapTarget = { di, ci };
    const list = $('#swap-list');
    const q = (($('#swap-search') || {}).value || '').trim().toLowerCase();
    const seen = new Set();
    const items = (D.catalog || []).filter(c => {
      const k = E.key(c.name);
      if (seen.has(k)) return false;
      seen.add(k);
      return !q || frName(k).toLowerCase().includes(q) || c.name.toLowerCase().includes(q);
    }).slice(0, 200);
    if (list) list.innerHTML = items.map(c => {
      const k = E.key(c.name);
      return `<button data-pick-card="${k}"><img src="assets/cards/${k}.png" alt="" onerror="this.style.display='none'"><span>${esc(frName(k))}</span><small>${E.elixir(k)} el</small></button>`;
    }).join('') || '<div class="empty">Aucune carte trouvée.</div>';
    modal.classList.remove('hidden');
  }
  const swapClose = $('#swap-close');
  if (swapClose) swapClose.addEventListener('click', () => $('#swap-modal').classList.add('hidden'));
  const swapSearch = $('#swap-search');
  if (swapSearch) swapSearch.addEventListener('input', () => {
    if (state.swapTarget) openSwap(state.swapTarget.di, state.swapTarget.ci);
  });
  const swapList = $('#swap-list');
  if (swapList) swapList.addEventListener('click', e => {
    const b = e.target.closest('[data-pick-card]');
    if (!b || !state.swapTarget) return;
    const { di, ci } = state.swapTarget;
    const k = b.dataset.pickCard;
    const cat = (D.catalog || []).find(x => E.key(x.name) === k) || {};
    if (state.generated && state.generated[di]) {
      state.generated[di].cards[ci] = {
        key: k, name: frName(k), level: 16,
        evo: false, hero: false
      };
    }
    $('#swap-modal').classList.add('hidden');
    renderGenerated();
    toast('Carte remplacée : ' + frName(k));
  });

  function doGenerate() {
    const box = $('#decks-results');
    box.innerHTML = '<div class="card"><span class="spinner"></span> Génération des decks…</div>';
    try {
      const baseOwned = (state.analyzedCards && state.analyzedCards.length) ? state.analyzedCards : ((D.player && D.player.cards) || []);
      // Fusion avec les niveaux communautaires (max par carte) pour refléter le niveau réel des membres connectés.
      const owned = baseOwned.map(c => {
        const k = E.key(c.name || c.key);
        const cl = (state.communityLevels || {})[k];
        const lvl = Math.max(c.level || 1, (cl && cl.level) || 0);
        return Object.assign({}, c, { level: lvl });
      });
      const decks = E.generateDecks(owned, {
        lock: splitList($('#lock-input').value),
        exclude: splitList($('#exclude-input').value),
        strategy: $('#strategy-select').value,
        count: 9
      });
      state.generated = decks;
      renderGenerated();
    } catch (e) {
      box.innerHTML = `<div class="card"><div class="advice"><i class="pill red">!</i>${esc(e.message)}</div></div>`;
    }
  }
  $('#btn-generate').addEventListener('click', doGenerate);

  /* ---------- Exposition pour le core ---------- */
  window.App.Decks = {
    cardMeta, deckCardInfo, wizardSpecialForms, renderAutoDecks, refreshDeckSuggestions,
    buildWizard, renderWizard, radarSvg, addToDeck, renderDeckBuilder, renderPicker, syncPicks,
    applyDeckLayout, linkForKeys, renderStrategyGuide, iconFor, frName, deckLinkFor,
    renderGenerated, openSwap, doGenerate
  };
  // L'initialisation est faite par le core (boot) après chargement de state.locked/excluded.
})();
PY