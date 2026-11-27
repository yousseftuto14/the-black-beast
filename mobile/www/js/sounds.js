/* Sons de The Golden Beast : clics doux, son de mise à jour et musique calme.
   Musique générative illimitée : tonalité et motif changent régulièrement.
   Tout est créé par Web Audio API : aucun fichier audio, aucun téléchargement. */
(function () {
  const KEY = 'cr_sound_prefs';
  let ctx = null, master = null, musicTimer = null, step = 0;
  let musicOn = true, sfxOn = true, volume = 0.7, ambiance = 'zen';
  let prefs = {};

  const AMBIANCES = {
    zen: { tempos: [410, 430, 455], shift: 0, vol: 0.020 },
    douceur: { tempos: [500, 530, 560], shift: 2, vol: 0.016 },
    eveil: { tempos: [340, 360, 380], shift: 4, vol: 0.018 }
  };

  try {
    const p = JSON.parse(localStorage.getItem(KEY) || '{}');
    prefs = p && typeof p === 'object' ? p : {};
    sfxOn = p.sfx !== false;
    musicOn = p.music !== false; /* musique activée par défaut */
    volume = typeof p.volume === 'number' ? Math.max(0, Math.min(1, p.volume)) : 0.7;
    ambiance = AMBIANCES[p.ambiance] ? p.ambiance : 'zen';
  } catch (e) {}

  function save() {
    try {
      const merged = Object.assign({}, prefs, { sfx: sfxOn, music: musicOn, volume, ambiance });
      localStorage.setItem(KEY, JSON.stringify(merged));
    } catch (e) {}
  }
  function ensure() {
    if (!ctx) {
      const Ctx = window.AudioContext || window.webkitAudioContext;
      if (Ctx) ctx = new Ctx();
    }
    if (ctx && !master) {
      master = ctx.createGain();
      master.gain.value = volume;
      master.connect(ctx.destination);
    }
    if (ctx && ctx.state === 'suspended') ctx.resume();
    return ctx;
  }
  function note(freq, duration, when, type, volume, attack) {
    const c = ensure();
    if (!c) return;
    const t = when || c.currentTime;
    const osc = c.createOscillator();
    const gain = c.createGain();
    osc.type = type || 'sine';
    osc.frequency.setValueAtTime(freq, t);
    const a = attack || 0.008;
    gain.gain.setValueAtTime(0.0001, t);
    gain.gain.exponentialRampToValueAtTime(volume || 0.05, t + a);
    gain.gain.exponentialRampToValueAtTime(0.0001, t + duration);
    osc.connect(gain); gain.connect(master || c.destination);
    osc.start(t); osc.stop(t + duration + 0.02);
    osc.onended = () => { try { gain.disconnect(); osc.disconnect(); } catch (e) {} };
  }
  const hz = midi => 440 * Math.pow(2, (midi - 69) / 12);

  /* Petit clic très doux pour la navigation. */
  function click() {
    if (!sfxOn) return;
    const c = ensure(); if (!c) return;
    note(1046, 0.055, c.currentTime, 'sine', 0.035);
    note(1568, 0.035, c.currentTime + 0.012, 'sine', 0.014);
  }

  /* Petit motif de suspense : une mise à jour arrive, on attire l'attention. */
  function suspense() {
    const c = ensure(); if (!c) return;
    const t = c.currentTime;
    note(392, 0.22, t, 'triangle', 0.05);
    note(466, 0.22, t + 0.16, 'triangle', 0.05);
    note(554, 0.28, t + 0.32, 'triangle', 0.05);
  }

  /* Son de mise à jour : suspense puis la sonorité de base « ting ». */
  function update() {
    if (!sfxOn) return;
    const c = ensure(); if (!c) return;
    suspense();
    const t = c.currentTime + 0.5;
    note(1318, 0.14, t, 'sine', 0.09);
    note(1760, 0.22, t + 0.085, 'sine', 0.085);
    note(2093, 0.30, t + 0.17, 'triangle', 0.03);
  }

  /* Alerte « mise à jour terminée » : 3 signaux avec la même sonorité, sans toucher
     à la musique d'ambiance, avec vibration si l'appareil la prend en charge. */
  function updateDone() {
    if (!sfxOn) return;
    const c = ensure(); if (!c) return;
    suspense();
    const base = c.currentTime + 0.5;
    for (let i = 0; i < 3; i++) {
      const t = base + i * 0.62;
      note(1318, 0.13, t, 'sine', 0.085);
      note(1760, 0.20, t + 0.08, 'sine', 0.08);
      note(2093, 0.26, t + 0.16, 'triangle', 0.028);
    }
    try { if (navigator.vibrate) navigator.vibrate([200, 120, 200, 120, 320]); } catch (e) {}
  }

  /* Signal privé développeur : quelqu'un vient d'entrer.
     Timbre volontairement différent (bois/cloche ronde, notes descendantes
     puis montantes) pour ne jamais se confondre avec les sons de mise à jour. */
  function memberJoin() {
    if (!sfxOn) return;
    const c = ensure(); if (!c) return;
    const t = c.currentTime;
    note(880, 0.10, t, 'square', 0.035);
    note(659, 0.10, t + 0.11, 'square', 0.035);
    note(523, 0.14, t + 0.22, 'triangle', 0.055);
    note(784, 0.22, t + 0.38, 'sine', 0.07);
  }

  /* Tonalités qui se succèdent : la musique change de couleur sans jamais s'arrêter. */
  const TONALITES = [
    { root: 60, deg: [0, 2, 4, 7, 9, 12, 14, 16] },  /* Do majeur */
    { root: 57, deg: [0, 3, 5, 7, 10, 12, 15, 17] }, /* La mineur */
    { root: 53, deg: [0, 2, 4, 7, 9, 12, 14, 16] },  /* Fa majeur */
    { root: 55, deg: [0, 2, 4, 5, 7, 9, 11, 12] },   /* Sol mixolydien */
    { root: 52, deg: [0, 3, 5, 7, 10, 12, 15, 17] }, /* Mi mineur */
    { root: 58, deg: [0, 2, 4, 7, 9, 12, 14, 16] },  /* Si bémol majeur */
    { root: 50, deg: [0, 2, 3, 5, 7, 9, 10, 12] }    /* Ré dorien */
  ];
  const PATTERNS = [
    [0, 2, 4, 2, 5, 4, 2, 1],
    [4, 2, 0, 2, 4, 5, 4, 2],
    [0, 3, 5, 3, 6, 5, 3, 2],
    [2, 4, 6, 4, 7, 6, 4, 2],
    [0, 2, 5, 7, 5, 2, 4, 0],
    [7, 5, 4, 2, 0, 2, 4, 5]
  ];
  const TEMPOS = [410, 430, 455, 425, 445];

  function playStep() {
    const c = ensure();
    if (!c || !musicOn) return;
    const t = c.currentTime;
    const phrase = Math.floor(step / 16);
    const amb = AMBIANCES[ambiance];
    const ton = TONALITES[(phrase + amb.shift) % TONALITES.length];
    const motif = PATTERNS[(phrase + Math.floor(step / 8)) % PATTERNS.length];
    const deg = motif[step % 8] % ton.deg.length;
    const midi = ton.root + ton.deg[deg];

    note(hz(midi + 12), 0.48, t, 'sine', amb.vol, 0.05);                 /* mélodie */
    if (step % 4 === 0) note(hz(midi - 12), 0.95, t, 'triangle', amb.vol * 0.6, 0.12); /* basse */
    if (step % 8 === 0) {
      [0, 2, 4].forEach(d => note(hz(ton.root + ton.deg[d]), 3.4, t, 'sine', amb.vol * 0.45, 0.4)); /* nappe */
    }
    if (step % 16 === 12) note(hz(ton.root + ton.deg[6] + 24), 0.7, t, 'sine', amb.vol * 0.35, 0.05);
    step++;
  }

  function scheduleNext() {
    if (!musicOn) return;
    playStep();
    musicTimer = setTimeout(scheduleNext, AMBIANCES[ambiance].tempos[step % 3]);
  }
  function startMusic() {
    if (musicTimer || !musicOn) return;
    const c = ensure();
    if (!c) return;
    if (c.state !== 'running') {
      /* Le contexte audio n'est réveillé qu'après une interaction : on attend. */
      try { c.resume().then(() => { if (musicOn && !musicTimer) scheduleNext(); }).catch(() => {}); } catch (e) {}
      return;
    }
    scheduleNext();
  }
  function stopMusic() {
    if (musicTimer) { clearTimeout(musicTimer); musicTimer = null; }
  }

  function setSfx(on) { sfxOn = !!on; save(); if (sfxOn) click(); return sfxOn; }
  function setMusic(on) {
    musicOn = !!on; save();
    if (musicOn) startMusic(); else stopMusic();
    return musicOn;
  }
  function setVolume(v) {
    volume = Math.max(0, Math.min(1, Number(v) || 0));
    if (master) master.gain.value = volume;
    save();
    return volume;
  }
  function setAmbiance(name) {
    if (!AMBIANCES[name]) return ambiance;
    ambiance = name; save();
    /* Application immédiate : on relance la boucle avec le nouveau tempo. */
    if (musicOn) {
      stopMusic();
      step = 0;
      startMusic();
      /* Petit aperçu audible pour confirmer le changement. */
      const t = ensure().currentTime;
      const amb = AMBIANCES[ambiance];
      note(523, 0.3, t, 'sine', amb.vol * 1.6, 0.02);
      note(659, 0.35, t + 0.18, 'sine', amb.vol * 1.6, 0.02);
    }
    return ambiance;
  }
  function toggleSfx() { return setSfx(!sfxOn); }
  function toggleMusic() { return setMusic(!musicOn); }

  window.CRSound = {
    init: ensure, click, update, updateDone, memberJoin, toggleSfx, toggleMusic,
    setSfx, setMusic, setVolume, setAmbiance,
    isMusicOn: () => musicOn, isSfxOn: () => sfxOn, getVolume: () => volume, getAmbiance: () => ambiance,
    startMusicIfWanted: () => { if (musicOn) startMusic(); }
  };

  /* Les navigateurs n'autorisent le son qu'après une interaction. */
  function unlock() {
    ensure();
    if (musicOn) startMusic();
    document.removeEventListener('pointerdown', unlock);
    document.removeEventListener('keydown', unlock);
  }
  document.addEventListener('pointerdown', unlock);
  document.addEventListener('keydown', unlock);
})();
