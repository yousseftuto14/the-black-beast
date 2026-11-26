/* Sons de The Black Beast : clics doux, son de mise à jour et musique calme.
   Tout est généré par Web Audio API : aucun fichier audio, aucun téléchargement. */
(function () {
  const KEY = 'cr_sound_prefs';
  let ctx = null, musicTimer = null, step = 0, musicOn = false, sfxOn = true;

  try {
    const p = JSON.parse(localStorage.getItem(KEY) || '{}');
    sfxOn = p.sfx !== false;
    musicOn = p.music === true;
  } catch (e) {}

  function save() {
    try { localStorage.setItem(KEY, JSON.stringify({ sfx: sfxOn, music: musicOn })); } catch (e) {}
  }
  function ensure() {
    if (!ctx) {
      const Ctx = window.AudioContext || window.webkitAudioContext;
      if (Ctx) ctx = new Ctx();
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
    osc.connect(gain); gain.connect(c.destination);
    osc.start(t); osc.stop(t + duration + 0.02);
    osc.onended = () => { try { gain.disconnect(); osc.disconnect(); } catch (e) {} };
  }

  /* Petit clic très doux pour la navigation. */
  function click() {
    if (!sfxOn) return;
    const c = ensure(); if (!c) return;
    note(1046, 0.055, c.currentTime, 'sine', 0.035);
    note(1568, 0.035, c.currentTime + 0.012, 'sine', 0.014);
  }

  /* Son de mise à jour : deux notes montantes, type « ting ». */
  function update() {
    if (!sfxOn) return;
    const c = ensure(); if (!c) return;
    note(1318, 0.14, c.currentTime, 'sine', 0.09);
    note(1760, 0.22, c.currentTime + 0.085, 'sine', 0.085);
    note(2093, 0.30, c.currentTime + 0.17, 'triangle', 0.03);
  }

  /* Musique d'ambiance calme, style médiéval léger, en boucle. */
  const MELODY = [523.25, 659.25, 783.99, 659.25, 587.33, 698.46, 880.00, 698.46,
                  523.25, 659.25, 783.99, 1046.50, 880.00, 783.99, 659.25, 587.33];
  const BASS = [130.81, 130.81, 174.61, 174.61, 146.83, 146.83, 196.00, 196.00];

  function playStep() {
    const c = ensure(); if (!c || !musicOn) return;
    const t = c.currentTime;
    note(MELODY[step % MELODY.length], 0.52, t, 'sine', 0.022, 0.05);
    if (step % 2 === 0) note(BASS[(step / 2) % BASS.length], 1.0, t, 'triangle', 0.016, 0.10);
    step++;
  }
  function startMusic() {
    if (musicTimer || !musicOn) return;
    ensure();
    playStep();
    musicTimer = setInterval(playStep, 430);
  }
  function stopMusic() {
    if (musicTimer) { clearInterval(musicTimer); musicTimer = null; }
  }

  function toggleSfx() { sfxOn = !sfxOn; save(); if (sfxOn) click(); return sfxOn; }
  function toggleMusic() {
    musicOn = !musicOn; save();
    if (musicOn) startMusic(); else stopMusic();
    return musicOn;
  }

  window.CRSound = {
    init: ensure, click, update, toggleSfx, toggleMusic,
    isMusicOn: () => musicOn, isSfxOn: () => sfxOn,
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
