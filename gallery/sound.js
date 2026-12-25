/**
 * Every sound in the gallery, made on the spot with Web Audio: nothing is loaded.
 *
 * CUES lists what is heard in each animation as [seconds, instrument, ...arguments], in step with the
 * tracks in art/blender/motion.py. TUNES holds sixteen-step phrases that are stretched over one loop, so
 * the music always lines up with the movement; a new phrase starts each time round.
 */

const every = (from, to, step, f) => { const out = []; for (let i = 0, t = from; t < to - 1e-6; t += step, i++) out.push(f(t, i)); return out; };
const ticks = (T, v = 1) => every(0, T, 0.5, (t, i) => [t, 'tick', v, i % 2 ? 2300 : 3000]);

export const CUES = {
  alice: {
    idle: [...ticks(1.2), [0.6, 'chain', 0.5], [1.0, 'hum', 430, 0.3, 1.12],
      ...every(1.25, 2.3, 0.075, (t, i) => [t, 'tick', 0.7 + i * 0.03, i % 2 ? 2300 : 3000]), [2.3, 'alarm'], [2.34, 'gasp', 470], [2.7, 'step', 1], [3.2, 'laugh', 480, 2], ...every(3.5, 4.4, 0.5, (t, i) => [t, 'tick', 1, i % 2 ? 2300 : 3000])],
    wave: [...ticks(3.5, 0.5), [0.62, 'hop'], [0.7, 'say', 470, 0.3, 1.35, 'e'], [1.02, 'step', 0.8], [1.5, 'hop'], [1.55, 'laugh', 500, 3], [1.9, 'step', 0.8], ...every(1.05, 2.5, 0.22, (t) => [t, 'swish', 0.25, 0.14])],
    twirl: [...ticks(0.8, 0.5), [0.75, 'swish', 0.9, 1.5], [0.95, 'sparkle', 0.8, 7, 0.12], [1.2, 'laugh', 500, 4], [2.35, 'step', 1], [2.5, 'chain', 0.6], ...every(3, 4, 0.5, (t, i) => [t, 'tick', 0.5, i % 2 ? 2300 : 3000])],
    ponder: [...ticks(2.2, 0.8), [0.75, 'hum', 400, 0.55, 0.9], [2.25, 'hop'], [2.3, 'idea'], [2.36, 'say', 500, 0.35, 1.4, 'a'], [2.62, 'step', 0.8], ...every(3, 4.5, 0.5, (t, i) => [t, 'tick', 0.6, i % 2 ? 2300 : 3000])],
    skip: [...ticks(3.5, 0.9), ...[0.45, 0.95, 1.45, 1.95, 2.45].map((t) => [t, 'hop']), ...[0.95, 1.45, 1.95, 2.45, 2.95].map((t) => [t, 'step', 0.8]), [1.2, 'laugh', 500, 3], [2.2, 'laugh', 520, 2], [2.98, 'chain', 0.5]],
    curtsy: [...ticks(2, 0.6), [0.5, 'swish', 0.3, 0.5], [0.9, 'hum', 450, 0.4, 1.12], [2.02, 'gasp', 480], [2.1, 'swish', 0.6, 0.25], [2.25, 'chain', 0.9], [2.4, 'swish', 0.6, 0.25], [2.55, 'chain', 0.8], [2.82, 'step', 0.9], [3.15, 'laugh', 490, 3], [4, 'tick', 0.6, 3000], [4.5, 'tick', 0.6, 2300]],
    swing: [[0.35, 'chain', 0.8], ...[1.02, 1.33, 1.56, 1.76, 1.97, 2.2].map((t) => [t, 'swish', 0.55, 0.18]), [1.35, 'laugh', 500, 3], ...every(0.9, 2.6, 0.17, (t, i) => [t, 'tick', 0.7, i % 2 ? 2300 : 3000]), [2.72, 'chain', 1], [2.8, 'say', 450, 0.7, 0.75, 'o'], [3.0, 'sparkle', 0.4, 3, 0.12], [3.4, 'sparkle', 0.35, 3, 0.12], [3.9, 'laugh', 480, 3]],
    peek: [...ticks(2.9, 0.7), [0.4, 'swish', 0.25, 0.35], [0.8, 'hum', 430, 0.35, 1.3], [1.65, 'swish', 0.35, 0.35], [2.0, 'hum', 450, 0.35, 1.35], [3.0, 'hop'], [3.05, 'gasp', 490], [3.28, 'step', 0.8], [3.3, 'chain', 0.6], [3.75, 'laugh', 500, 3], [4.5, 'tick', 0.6, 2300]],
    shiver: [[0.1, 'breath', 0.7, 0.9], ...every(0.85, 2.45, 0.096, (t, i) => [t, 'chatter', 0.35 + 0.3 * Math.sin(((t - 0.85) / 1.6) * Math.PI), i % 2]), [1.1, 'say', 470, 0.8, 0.9, 'u'], ...every(0.9, 2.3, 0.35, (t) => [t, 'chain', 0.35]), [2.42, 'swish', 0.5, 0.16], [2.57, 'swish', 0.5, 0.16], [2.72, 'swish', 0.4, 0.16], [3.1, 'hmph', 470], [3.5, 'tick', 0.8, 3000], [4, 'tick', 0.8, 2300]],
  },
  alice_short: {
    idle: [...ticks(2.4, 0.8), [0.75, 'sigh', 380, 0.5], [2.45, 'swish', 0.25, 0.15], [2.6, 'creak', 0.35], [2.66, 'hmph', 390], [2.8, 'chain', 0.5], ...every(3, 5, 0.5, (t, i) => [t, 'tick', 1, i % 2 ? 2300 : 3000])],
    startle: [[0, 'tick', 0.8, 3000], [0.36, 'creak', 0.9], [0.45, 'gasp', 400], [0.5, 'swish', 0.6, 0.2], [0.62, 'step', 0.8], [0.68, 'chain', 0.9], ...every(1, 2.75, 0.25, (t, i) => [t, 'tick', 1.1, i % 2 ? 2300 : 3000]), [2.76, 'sigh', 380, 0.65], [3.5, 'tick', 0.8, 2300], [4, 'tick', 0.8, 3000]],
  },
  alice_patch: {
    idle: [...every(0, 6, 1, (t, i) => [t, 'tick', 1.1, i % 2 ? 1500 : 1900]), [1.05, 'swish', 0.2, 0.5], [1.5, 'chain', 0.4], [2.2, 'breath', 0.35, 0.7], [4.3, 'sigh', 330, 0.5]],
    stand: [[0, 'tick', 1, 1900], [0.35, 'swish', 0.5, 0.35], [0.82, 'swish', 1.1, 0.18], [0.98, 'step', 1.3], [1, 'say', 390, 0.24, 0.72, 'a'], [1.03, 'chain', 1.2], [1.05, 'steel', 0.35], ...every(1.5, 3.4, 0.5, (t, i) => [t, 'tick', 1.2, i % 2 ? 1500 : 1900]), [3.3, 'breath', 0.35, 0.6], [4, 'tick', 1, 1900], [4.4, 'chain', 0.3]],
  },
  mitzi: {
    idle: [[0.7, 'yawn', 360, 1.15], [2.5, 'snore', 170, 0.7], [3.35, 'snore', 170, 0.6], [4.02, 'creak', 0.6], [4.08, 'gasp', 430], [4.72, 'laugh', 420, 3]],
    wink: [[0.55, 'hum', 370, 0.35, 0.92], [1.02, 'swish', 0.4, 0.25], [1.07, 'sparkle', 1, 4, 0.06], [1.45, 'laugh', 440, 2], [2.3, 'swish', 0.2, 0.4]],
    giggle: [[0.45, 'hum', 400, 0.2, 1.1], ...every(0.9, 2.5, 0.17, (t, i) => [t, 'ha', 430 + (i % 3) * 30 - i * 6, i > 2 && i < 7 ? 1 : 0.6]), [2.62, 'sparkle', 0.4, 2, 0.09]],
    lift: [[0.45, 'hum', 380, 0.25, 0.88], [0.72, 'swish', 1.3, 0.62], [1.36, 'step', 1.1], [1.4, 'creak', 0.4], [1.46, 'laugh', 440, 2], [2.02, 'swish', 0.3, 0.2], [2.36, 'step', 0.5], [2.66, 'yawn', 370, 0.75], [3.66, 'swish', 0.9, 0.55], [4.26, 'slam', 1.1], [4.45, 'laugh', 430, 3]],
    cat: [[0.45, 'hum', 380, 0.25, 0.9], [1.0, 'meow', 470, 0.6], [1.0, 'sparkle', 0.4, 3, 0.07], [1.2, 'step', 0.35], [1.6, 'step', 0.35], [2.05, 'meow', 540, 0.42], [2.25, 'step', 0.35], [2.65, 'step', 0.35], [2.85, 'laugh', 440, 3]],
    kiss: [[0.5, 'hum', 380, 0.3, 1.12], [1.3, 'smooch', 1], [1.58, 'swish', 0.4, 0.35], [1.65, 'sparkle', 0.9, 7, 0.11], [2.2, 'laugh', 440, 2], [3.2, 'sparkle', 0.4, 2, 0.05]],
    spin: [[0.4, 'hum', 370, 0.3, 0.9], [0.8, 'swish', 0.9, 0.35], ...[1.1, 1.38, 1.6, 1.8, 2.0, 2.2, 2.45, 2.75].map((t, i) => [t, 'scrape', 0.42 - i * 0.03]), [1.75, 'yawn', 370, 0.8], [3.14, 'step', 1.1], [3.16, 'creak', 0.5], [3.35, 'laugh', 430, 2]],
    pout: [[0.35, 'hum', 390, 0.16, 0.8], [0.63, 'step', 1], [0.89, 'step', 1.1], [0.98, 'hmph', 420], [2.25, 'hum', 370, 0.35, 1.3], [2.98, 'hmph', 440], [3.7, 'laugh', 450, 4]],
    dance: [...every(0, 4, 0.5, (t, i) => [t, 'step', i % 2 ? 0.45 : 0.7]), ...every(0.25, 4, 0.5, (t) => [t, 'shaker', 0.7]), [0.05, 'hum', 392, 0.4, 1.12], [0.5, 'hum', 494, 0.35, 0.9], [1.0, 'laugh', 440, 2], [2.0, 'hum', 392, 0.4, 1.12], [2.5, 'hum', 440, 0.4, 1.2], [3.25, 'laugh', 460, 2]],
  },
  victoria: {
    idle: [[0.4, 'swish', 0.4, 0.3], [0.65, 'step', 0.7], [1.55, 'swish', 0.5, 0.4], [1.85, 'step', 0.7], [2.95, 'swish', 0.3, 0.3], [3.33, 'slam', 0.7], [3.34, 'steel', 0.8], [3.85, 'sigh', 260, 0.4]],
    wine: [[0.35, 'slosh', 0.7], [0.68, 'slosh', 0.6], [0.95, 'clink', 0.35], [1.98, 'gulp', 0.9], [2.32, 'gulp', 0.8], [2.8, 'sigh', 290, 0.75], [3.55, 'clink', 0.7], [3.65, 'hum', 270, 0.5, 1.12], [3.9, 'slosh', 0.4]],
    hair_toss: [[0.55, 'swish', 0.25, 0.35], [1.12, 'swish', 1, 0.45], [1.4, 'sparkle', 0.6, 5, 0.07], [1.62, 'hmph', 290], [2.0, 'swish', 0.3, 0.5]],
    challenge: [[0.5, 'swish', 0.4, 0.4], [0.95, 'step', 0.9], [1.24, 'swish', 1.2, 0.2], [1.42, 'steel', 1.2], [1.42, 'step', 1.2], [1.4, 'say', 330, 0.32, 0.75, 'a'], [2.75, 'swish', 0.4, 0.4], [3.28, 'slam', 0.5], [3.29, 'steel', 0.4]],
    salute: [[0.5, 'swish', 0.4, 0.3], [0.97, 'slam', 0.8], [0.98, 'steel', 0.9], [1.0, 'step', 1.1], [1.7, 'breath', 0.3, 0.6], [2.0, 'hum', 262, 0.6, 0.9], [3.15, 'swish', 0.35, 0.35]],
    guard: [[0.4, 'say', 320, 0.24, 0.75, 'a'], [0.45, 'swish', 0.9, 0.3], [0.8, 'step', 1.3], [0.84, 'steel', 0.8], [0.88, 'swish', 0.4, 0.2], [1.95, 'hum', 280, 0.45, 1.12], [2.85, 'swish', 0.4, 0.22], [3.05, 'steel', 0.5], [4.4, 'step', 0.8]],
    soften: [[0.8, 'hum', 290, 0.4, 1.12], [1.8, 'sigh', 310, 0.7], [1.75, 'sparkle', 0.35, 4, 0.16], [3.0, 'gasp', 330], [3.67, 'slam', 0.6], [3.68, 'steel', 0.6], [3.85, 'hmph', 290], [4.6, 'swish', 0.2, 0.4]],
    rose: [[0.4, 'swish', 0.2, 0.4], [1.75, 'breath', 0.55, 0.55], [2.5, 'sigh', 300, 0.75], [2.4, 'sparkle', 0.35, 4, 0.14], [3.05, 'swish', 0.25, 0.35], [3.4, 'hum', 280, 0.4, 1.15]],
    laugh: [[0.55, 'hum', 280, 0.3, 0.9], ...every(1.2, 2.85, 0.19, (t, i) => [t, 'say', 392 - (i % 3) * 14, 0.15, 0.94, 'o']), [2.98, 'step', 0.6], [3.15, 'hmph', 260], [3.2, 'swish', 0.2, 0.3]],
  },
  hestia: {
    idle: [[0.05, 'crackle', 1, 2.4], [0.4, 'choir', 4, 1.9, 0.7], [2.55, 'dread', 1.5], [2.85, 'bell', 98, 0.9], [2.9, 'crackle', 2, 0.8], [4.0, 'crackle', 1, 1.8], [4.2, 'choir', 2, 1.6, 0.6]],
    bless: [[0.1, 'crackle', 1, 1.5], [0.9, 'choir', 0, 1.6, 0.7], [2.2, 'choir', 4, 2.0, 0.9], [2.4, 'sparkle', 0.7, 6, 0.13], [2.4, 'handbell', 1], [2.9, 'handbell', 0.8], [3.4, 'handbell', 0.6]],
    laugh: [[0.1, 'crackle', 1, 1.3], [1.15, 'dread', 2.4], ...every(1.5, 3.1, 0.16, (t, i) => [t, 'ha', 330 - i * 13, 0.35 + i * 0.07]), [2.5, 'bell', 82, 0.8], [3.8, 'crackle', 1, 0.6]],
    snuff: [[0.1, 'crackle', 1, 1.2], [0.75, 'breath', 0.35, 0.5], [1.15, 'blow', 1, 0.42], [1.55, 'hiss'], [1.6, 'dread', 1.9], [2.15, 'bell', 82, 0.9], [2.35, 'ha', 250, 0.5], [2.6, 'ha', 225, 0.5], [3.32, 'ignite'], [3.5, 'crackle', 1.3, 1.4]],
    hush: [[0.05, 'crackle', 0.9, 1.6], [0.45, 'swish', 0.25, 0.4], [1.05, 'shush', 0.9, 0.8], [1.9, 'dread', 1], [2.05, 'bell', 82, 0.7], [3.0, 'laugh', 330, 2], [3.2, 'crackle', 0.9, 1.1]],
    knock: [...[0.9, 1.8, 2.7].flatMap((t, i) => [[t, 'slam', 0.7 + i * 0.12], [t + 0.02, 'bell', 98, 0.55 + i * 0.12]]), [0.1, 'crackle', 0.9, 2.8], [3.0, 'dread', 1.4], [3.56, 'slam', 0.9], [3.58, 'bell', 58, 0.9], [4.4, 'hum', 310, 0.45, 1.15], [4.4, 'crackle', 0.9, 1]],
    offer: [[0.05, 'crackle', 0.9, 1.2], [0.85, 'swish', 0.3, 0.5], [1.2, 'ignite'], [1.3, 'crackle', 1.7, 2.2], [1.48, 'say', 330, 0.4, 1.15, 'a'], [1.8, 'choir', 2, 2.0, 0.8], [2.55, 'hum', 330, 0.45, 1.12], [3.6, 'crackle', 0.8, 1.3]],
    hymn: [[0.05, 'crackle', 0.6, 5.5], [0.25, 'say', 392, 0.65, 1.12, 'a'], [0.95, 'say', 440, 0.45, 0.9, 'o'], [1.65, 'say', 392, 0.8, 1.19, 'a'], [2.5, 'say', 466, 0.5, 0.94, 'o'], [3.2, 'say', 440, 0.55, 1.12, 'a'], [3.8, 'say', 523, 1.35, 1.12, 'o'], [0.1, 'choir', 0, 1.7, 0.8], [1.6, 'choir', 3, 1.6, 0.8], [3.7, 'choir', 4, 1.9, 1.1]],
    tilt: [[0.05, 'crackle', 0.8, 1.9], [0.72, 'crack', 0.7], [1.32, 'crack', 0.9], [1.9, 'dread', 1.25], [1.98, 'crack', 1.3], [2.2, 'bell', 73, 0.8], [3.12, 'crack', 1.1], [3.14, 'swish', 0.6, 0.14], [3.45, 'laugh', 340, 3], [3.3, 'crackle', 0.9, 1.6]],
  },
  hestia_unveiled: {
    idle: [[0.05, 'crackle', 1.3, 2.4], [0.4, 'choir', 1, 1.9, 0.7], [1.3, 'handbell', 0.4], [2.55, 'dread', 1.6], [2.85, 'bell', 73, 1.1], [3.0, 'lowing', 105, 0.8, 0.5], [4.2, 'choir', 0, 1.6, 0.6]],
    stare: [[0.05, 'crackle', 1.1, 1.4], [0.8, 'dread', 2.7], [1.55, 'bell', 73, 0.9], [2.44, 'creak', 0.8], [2.62, 'ha', 235, 0.5], [2.82, 'ha', 215, 0.4], [3.7, 'crackle', 1, 1.2]],
    flare: [[0.1, 'crackle', 0.8, 0.8], [0.65, 'hum', 300, 0.35, 1.15], [1.05, 'ignite'], [1.2, 'crackle', 2.4, 2.2], [1.6, 'choir', 1, 1.9, 0.9], [1.9, 'laugh', 330, 4], [3.3, 'hiss'], [3.7, 'crackle', 0.9, 1.1]],
    toss: [[0.1, 'crackle', 0.9, 1.1], [0.95, 'snort', 0.9, 0.4], [1.4, 'swish', 1.2, 0.24], [1.62, 'handbell', 1.1], [1.86, 'handbell', 0.6], [2.12, 'step', 0.6], [2.15, 'crackle', 1, 2], [2.9, 'laugh', 350, 2]],
  },
  hestia_ascendant: {
    idle: [[0.05, 'choir', 0, 2.8, 1], [0.1, 'flap', 0.7], [1.5, 'sparkle', 0.4, 5, 0.16], [3.1, 'flap', 0.8], [3.0, 'choir', 4, 2.8, 1], [3.3, 'laugh', 400, 4], [2.0, 'pages', 0.6], [4.9, 'pages', 0.6], [0.7, 'handbell', 0.6], [3.75, 'handbell', 0.5]],
    unfold: [[0.4, 'pages', 0.7], [0.95, 'pages', 0.8], [1.3, 'hum', 290, 0.6, 0.92], [2.14, 'flap', 1.3], [2.3, 'sparkle', 0.9, 7, 0.08], [2.35, 'choir', 0, 2.3, 1.2], [2.42, 'handbell', 0.9], [2.5, 'laugh', 420, 4], [3.6, 'pages', 0.5]],
    sing: [[0.05, 'choir', 0, 1.9, 1.1], [0.72, 'say', 440, 0.75, 1.12, 'a'], [1.5, 'say', 494, 0.55, 0.9, 'o'], [2.0, 'choir', 3, 1.7, 1.1], [2.12, 'say', 523, 0.7, 1.12, 'a'], [2.9, 'say', 587, 1.25, 1.12, 'a'], [3.0, 'choir', 4, 2.2, 1.4], [3.2, 'handbell', 0.7], [3.3, 'flap', 0.5], [4.25, 'say', 440, 0.45, 0.9, 'o'], [4.8, 'pages', 0.5]],
    land: [[0.3, 'flap', 0.8], [1.02, 'slam', 0.9], [1.05, 'handbell', 1], [1.2, 'pages', 0.7], [1.85, 'hum', 330, 0.4, 1.3], [2.82, 'laugh', 400, 3], [3.05, 'flap', 1.1], [3.4, 'sparkle', 0.5, 5, 0.1], [3.4, 'choir', 4, 1.3, 0.7]],
  },
  white_ox: {
    idle: [[0.0, 'snort', 0.45, 1.3], [3.0, 'snort', 0.6, 1.1], [0.2, 'choir', 0, 3, 0.8], [3.2, 'choir', -3, 2.7, 0.8], [1.35, 'bell', 196, 0.6], [4.6, 'bell', 196, 0.7], [1.6, 'flap', 0.7], [4.9, 'pages', 0.6]],
    toll: [[0.1, 'snort', 0.4, 0.6], [0.75, 'bell', 196, 1.1], [2.05, 'bell', 175, 1.1], [3.35, 'bell', 147, 1.2], [0.8, 'choir', 0, 2.4, 0.6], [3.4, 'choir', -3, 2.4, 0.8], [4.6, 'snort', 0.5, 0.9]],
    shelter: [[0.55, 'flap', 0.8], [0.9, 'pages', 0.8], [1.5, 'pages', 0.6], [1.9, 'bell', 196, 0.4], [1.7, 'choir', 0, 2.8, 1], [2.3, 'lowing', 92, 1.1, 0.4], [3.9, 'flap', 0.7], [4.3, 'pages', 0.7], [4.9, 'snort', 0.4, 0.9]],
    listen: [[0.35, 'swish', 0.3, 0.4], [0.65, 'bell', 196, 0.45], [1.3, 'snort', 0.35, 0.5], [2.3, 'swish', 0.3, 0.45], [2.6, 'bell', 196, 0.45], [3.3, 'snort', 0.35, 0.5], [4.3, 'pages', 0.5], [4.6, 'bell', 147, 0.6], [4.7, 'snort', 0.7, 0.9]],
  },
  white_ox_open: {
    idle: [[0.0, 'dread', 2.4], [0.95, 'snort', 1.1, 0.4], [1.45, 'lowing', 78, 1.5, 1], [1.45, 'bell', 98, 1.1], [3.35, 'bell', 98, 0.8], [3.4, 'snort', 0.9, 0.5], ...[0.2, 2.2, 4.2].map((t) => [t, 'flap', 1.1]), [3.6, 'dread', 2.2], [5.1, 'pages', 0.7]],
    bellow: [[0.3, 'snort', 1, 0.7], [0.5, 'dread', 3.6], [1.42, 'flap', 1.4], [1.45, 'lowing', 92, 1.75, 1.2], [1.5, 'bell', 82, 1.1], [1.55, 'slam', 0.6], [2.3, 'pages', 0.9], [3.6, 'step', 1.4], [3.62, 'bell', 98, 0.7], [4.3, 'snort', 0.9, 0.8]],
    loom: [[0.3, 'dread', 2.6], [0.6, 'step', 0.9], [1.5, 'bell', 73, 0.8], [1.85, 'snort', 1.1, 0.6], [2.7, 'dread', 2.2], [3.2, 'snort', 0.9, 0.7], [3.4, 'bell', 73, 0.6], [4.5, 'pages', 0.5]],
    paw: [[0.1, 'snort', 0.8, 0.4], ...[0.62, 1.42, 2.22].flatMap((t, i) => [[t, 'scrape', 0.8 + i * 0.2], [t + 0.02, 'step', 0.8 + i * 0.2]]), [1.1, 'dread', 2.3], [2.55, 'snort', 1.2, 0.35], [3.02, 'flap', 1.3], [3.12, 'slam', 1], [3.15, 'bell', 98, 1.1], [3.2, 'lowing', 88, 0.9, 0.8]],
  },
  charon: {
    idle: [[0.6, 'swish', 0.2, 0.2], [0.76, 'coin', 1], ...every(0.86, 1.8, 0.078, (t, i) => [t, 'spin', 0.35 + 0.25 * Math.sin((i / 12) * Math.PI)]), [1.86, 'catch'], [2.0, 'laugh', 370, 2], ...every(3.05, 4.05, 0.0917, (t, i) => [t, 'jar', 0.35 + 0.5 * Math.sin(((t - 3) / 1.1) * Math.PI)]), [3.12, 'squeak', 900], [3.5, 'squeak', 1040], [3.8, 'squeak', 860]],
    smirk: [[0.65, 'hum', 330, 0.3, 0.9], [1.2, 'hum', 300, 0.55, 1.28], [1.6, 'jar', 0.6], [1.95, 'jar', 0.5], [2.0, 'squeak', 880], [2.25, 'jar', 0.3], [2.7, 'swish', 0.2, 0.4]],
    shrug: [[0.42, 'say', 350, 0.14, 1.1, 'a'], [0.76, 'say', 370, 0.16, 0.95, 'o'], [1.0, 'swish', 0.4, 0.3], [1.25, 'jar', 0.6], [1.3, 'say', 330, 0.55, 1.35, 'o'], [2.5, 'jar', 0.4], [2.55, 'squeak', 840], [2.82, 'say', 360, 0.25, 0.8, 'a']],
    bow: [[0.32, 'say', 360, 0.22, 1.2, 'a'], [0.62, 'swish', 0.4, 0.3], [1.05, 'swish', 0.9, 0.5], [1.5, 'step', 0.7], [1.5, 'fanfare'], [1.55, 'jar', 0.6], [2.4, 'squeak', 900], [2.6, 'laugh', 360, 2], [3.2, 'swish', 0.3, 0.5]],
    examine: [[0.45, 'hum', 330, 0.4, 0.9], [1.0, 'jar', 0.5], [1.3, 'hum', 310, 0.6, 1.3], [1.5, 'squeak', 960], ...every(1.55, 2.5, 0.19, (t) => [t, 'jar', 0.35]), [2.0, 'squeak', 1080], [2.4, 'squeak', 900], [2.75, 'say', 350, 0.25, 1.25, 'a'], [3.35, 'laugh', 370, 3]],
    juggle: [[0.4, 'hum', 330, 0.25, 0.9], [0.84, 'swish', 0.9, 0.3], [0.95, 'squeak', 900], [1.15, 'squeak', 1120], [1.38, 'squeak', 1300], [1.62, 'squeak', 1080], [1.95, 'catch'], [1.97, 'jar', 1], ...every(2.1, 2.8, 0.16, (t) => [t, 'jar', 0.4]), [2.3, 'squeak', 860], [2.62, 'laugh', 370, 4]],
    ferry: [...[0, 2.75].flatMap((s) => [[s + 0.45, 'splash', 0.5], [s + 1.1, 'splash', 0.9], [s + 1.14, 'step', 0.5], [s + 1.3, 'slosh', 0.9], [s + 1.75, 'slosh', 0.7], [s + 2.2, 'creak', 0.3]]), [0.9, 'hum', 294, 0.5, 1.12], [1.45, 'hum', 349, 0.7, 0.9], [3.3, 'say', 330, 0.4, 1.19, 'o'], [3.8, 'hum', 392, 0.5, 0.89], [4.4, 'hum', 294, 0.6, 1.0], [2.5, 'squeak', 860]],
    cackle: [[0.3, 'hum', 300, 0.45, 0.8], ...every(1.15, 2.8, 0.15, (t, i) => [t, 'ha', 420 - (i % 4) * 26 + i * 5, 0.9]), ...every(1.2, 2.75, 0.23, (t) => [t, 'jar', 0.5]), [1.5, 'squeak', 940], [2.2, 'squeak', 1060], [3.05, 'say', 340, 0.1, 0.8, 'e'], [3.25, 'say', 330, 0.12, 0.8, 'e'], [3.75, 'jar', 0.3]],
    pronounce: [[0.55, 'hum', 330, 0.45, 0.85], [1.6, 'hum', 330, 0.45, 1.2], [2.3, 'idea'], [2.32, 'gasp', 390], [2.75, 'say', 350, 0.2, 1.1, 'a'], [3.0, 'say', 340, 0.32, 0.75, 'e'], [3.3, 'bell', 131, 0.45], [3.5, 'laugh', 370, 4], [4.0, 'jar', 0.5], [4.3, 'squeak', 820]],
  },
};

const _ = null;
/** root (MIDI), timbre, scale and phrases, all in scale degrees; `low` is held under each phrase. */
const MINOR = [0, 2, 3, 5, 7, 8, 10], DORIAN = [0, 2, 3, 5, 7, 9, 10], PHRYGIAN = [0, 1, 3, 5, 7, 8, 10];
export const TUNES = {
  alice: { root: 69, scale: MINOR, on: 'box', v: 0.8, low: [0, 5, 3, 4], lines: [[0, _, 2, _, 4, _, 7, _, 6, _, 4, _, 2, _, 4, _], [5, _, 4, _, 2, _, 0, _, 2, _, 4, _, 7, _, _, _], [3, _, 5, _, 7, _, 9, _, 7, _, 5, _, 4, _, 2, _], [4, _, 2, _, 1, _, 2, _, -1, _, _, _, 1, _, _, _]] },
  alice_short: { root: 64, scale: MINOR, on: 'box', v: 0.65, low: [0, 5, 3, 4], lines: [[0, _, _, _, 4, _, _, _, 2, _, _, _, _, _, _, _], [5, _, _, _, 4, _, _, _, 0, _, _, _, _, _, _, _], [3, _, _, _, 5, _, _, _, 4, _, _, _, 2, _, _, _], [1, _, _, _, 2, _, _, _, -1, _, _, _, _, _, _, _]] },
  alice_patch: { root: 57, scale: PHRYGIAN, on: 'box', v: 0.7, low: [0, -2, 1, 0], lines: [[0, _, _, _, _, _, 4, _, _, _, _, _, _, _, _, _], [2, _, _, _, _, _, 1, _, _, _, _, _, _, _, _, _], [3, _, _, _, _, _, 5, _, _, _, 4, _, _, _, _, _], [1, _, _, _, _, _, 0, _, _, _, _, _, _, _, _, _]] },
  mitzi: { root: 67, scale: DORIAN, on: 'pluck', v: 0.75, low: [0, 3, 0, 4], lines: [[0, _, _, 2, 4, _, _, 2, 5, _, 4, _, 2, _, _, _], [3, _, _, 5, 7, _, _, 5, 4, _, 2, _, 0, _, _, _], [0, _, _, 2, 4, _, _, 7, 6, _, 5, _, 4, _, _, _], [4, _, 3, _, 2, _, 1, _, 0, _, _, _, _, _, -3, _]] },
  victoria: { root: 62, scale: MINOR, on: 'pluck', v: 0.75, low: [0, -2, -3, -1], lines: [[0, _, _, _, 4, _, _, 3, 2, _, _, _, _, _, 1, _], [2, _, _, _, 5, _, _, 4, 3, _, _, _, _, _, 2, _], [4, _, _, _, 7, _, _, 6, 5, _, _, _, 4, _, 2, _], [1, _, _, _, 2, _, 1, _, -1, _, _, _, _, _, _, _]] },
  hestia: { root: 62, scale: MINOR, on: 'box', v: 0.5, low: [0, 5, 3, 4], lines: [[0, _, _, _, 2, _, _, _, 4, _, _, _, 2, _, _, _], [5, _, _, _, 4, _, _, _, 2, _, _, _, _, _, _, _], [3, _, _, _, 5, _, _, _, 7, _, _, _, 5, _, _, _], [4, _, _, _, 1, _, _, _, 0, _, _, _, _, _, _, _]] },
  hestia_unveiled: { root: 61, scale: PHRYGIAN, on: 'box', v: 0.5, low: [0, 1, 0, -1], lines: [[0, _, _, _, 1, _, _, _, 4, _, _, _, _, _, _, _], [3, _, _, _, 1, _, _, _, 0, _, _, _, _, _, _, _]] },
  hestia_ascendant: { root: 64, scale: MINOR, on: 'box', v: 0.8, low: [0, 5, 3, 6], lines: [[0, _, 4, _, 7, _, 9, _, 7, _, 4, _, 2, _, 4, _], [5, _, 7, _, 9, _, 11, _, 9, _, 7, _, 4, _, 5, _], [3, _, 5, _, 7, _, 10, _, 9, _, 7, _, 5, _, _, _], [6, _, 8, _, 4, _, 6, _, 7, _, _, _, _, _, _, _]] },
  white_ox: { root: 50, scale: MINOR, on: 'box', v: 0.45, low: [0, 5, 3, 4], lines: [[7, _, _, _, _, _, 9, _, 11, _, _, _, _, _, _, _], [12, _, _, _, _, _, 11, _, 9, _, _, _, _, _, _, _]] },
  white_ox_open: { root: 41, scale: PHRYGIAN, on: 'pulse', v: 1, low: [0, 0, 1, 0], lines: [[0, _, 0, 0, _, 0, 1, _, 0, _, 0, 0, _, 3, 1, _], [0, _, 0, 0, _, 0, 1, _, 0, _, 0, 0, _, -1, -2, _]] },
  charon: { root: 53, scale: DORIAN, on: 'pluck', v: 0.95, low: [0, 3, 4, 0], lines: [[0, _, 2, _, 4, 5, _, 4, _, 2, _, 0, 1, _, 2, _], [3, _, 5, _, 7, 8, _, 7, _, 5, _, 3, 4, _, 5, _], [4, _, 6, _, 8, _, 7, 6, _, 4, _, 2, 3, _, 1, _], [0, _, 4, _, 0, _, 2, _, 0, _, _, _, -3, _, _, _]] },
};

/** How far down each voice, and everything she handles, is tuned. */
const PITCH = { charon: 0.6 };

const VOWEL = { a: [850, 1450], e: [560, 2150], o: [480, 900], m: [280, 1100], u: [380, 800] };

export class Sound {
  /** ctx may be an OfflineAudioContext, which is how the videos get their sound. */
  constructor(ctx, out = ctx.destination) {
    this.ctx = ctx;
    this.k = 1;
    this.level = ctx.createGain();
    const lim = ctx.createDynamicsCompressor();
    lim.threshold.value = -14;
    lim.ratio.value = 6;
    lim.attack.value = 0.003;
    lim.release.value = 0.18;
    const spare = ctx.createGain();
    spare.gain.value = 0.72;                              // room for the hammer
    this.level.connect(lim).connect(spare).connect(out);
    this.sfx = ctx.createGain();
    this.sfx.gain.value = 2;
    this.music = ctx.createGain();
    this.music.gain.value = 1.15;
    this.sfx.connect(this.level);
    this.music.connect(this.level);
    // the room: a short stone echo
    let seed = 7;
    this.rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
    const n = ctx.sampleRate, ir = ctx.createBuffer(2, n * 1.8, n);
    for (let c = 0; c < 2; c++) { const d = ir.getChannelData(c); for (let i = 0; i < d.length; i++) d[i] = (this.rnd() * 2 - 1) * (1 - i / d.length) ** 3.2; }
    const room = ctx.createConvolver();
    room.buffer = ir;
    const wet = ctx.createGain();
    wet.gain.value = 0.22;
    this.sfx.connect(room);
    this.music.connect(room);
    room.connect(wet).connect(this.level);
    this.hash = ctx.createBuffer(1, n * 2, n);
    const h = this.hash.getChannelData(0);
    for (let i = 0; i < h.length; i++) h[i] = this.rnd() * 2 - 1;
  }

  /** Plays whatever falls in [from, to) of an animation that lasts T seconds; `at` is the clock time of `from`. */
  span(who, move, T, from, to, at, loop = 0, speed = 1) {
    this.k = PITCH[who] || 1;
    for (const [t, name, ...args] of CUES[who]?.[move] || []) if (t >= from && t < to) this[name](at + (t - from) / speed, ...args);
    this.k = 1;
    const tune = TUNES[who];
    if (!tune) return;
    const line = tune.lines[loop % tune.lines.length], step = T / 16;
    const note = (d) => { const n = tune.scale.length, o = Math.floor(d / n); return 440 * 2 ** ((tune.root + 12 * o + tune.scale[d - o * n] - 69) / 12); };
    line.forEach((d, i) => { const t = i * step; if (d !== null && t >= from && t < to) this[tune.on](at + (t - from) / speed, note(d), tune.v); });
    if (from <= 0 && to > 0) this.pad(at, note(tune.low[loop % tune.low.length] - 7), T / speed);
  }

  /* ------------------------------------------------ parts */

  env(t, v, attack, dur, bus = this.sfx) {
    const g = this.ctx.createGain();
    g.gain.setValueAtTime(0.0001, t);
    g.gain.linearRampToValueAtTime(v, t + attack);
    g.gain.exponentialRampToValueAtTime(0.0001, t + Math.max(dur, attack + 0.01));
    g.connect(bus);
    return g;
  }

  tone(t, f, dur, v, { type = 'sine', to = f, attack = 0.004, bus, cut } = {}) {
    f *= this.k;
    to *= this.k;
    const o = this.ctx.createOscillator(), g = this.env(t, v, attack, dur, bus);
    o.type = type;
    o.frequency.setValueAtTime(f, t);
    if (to !== f) o.frequency.exponentialRampToValueAtTime(to, t + dur);
    if (cut) { const q = this.ctx.createBiquadFilter(); q.type = 'lowpass'; q.frequency.value = cut; o.connect(q).connect(g); } else o.connect(g);
    o.start(t);
    o.stop(t + dur + 0.02);
  }

  noise(t, dur, v, { type = 'bandpass', f = 1000, to = f, q = 1, attack = 0.004 } = {}) {
    f *= this.k;
    to *= this.k;
    const s = this.ctx.createBufferSource(), b = this.ctx.createBiquadFilter();
    s.buffer = this.hash;
    s.loop = true;
    b.type = type;
    b.Q.value = q;
    b.frequency.setValueAtTime(f, t);
    if (to !== f) b.frequency.exponentialRampToValueAtTime(to, t + dur);
    s.connect(b).connect(this.env(t, v, attack, dur));
    s.start(t, this.rnd() * 1.5);
    s.stop(t + dur + 0.02);
  }

  /** A small sung vowel: a buzzy tone through two resonances, with a little breath. */
  sing(t, pts, dur, v, vowel = 'a', breath = 0.15) {
    const chest = Math.sqrt(this.k);                      // a deeper voice also comes from a bigger throat
    pts = pts.map((f) => f * this.k);
    const o = this.ctx.createOscillator();
    o.type = 'sawtooth';
    pts.forEach((f, i) => { const at = t + (dur * i) / Math.max(1, pts.length - 1); if (i) o.frequency.linearRampToValueAtTime(f, at); else o.frequency.setValueAtTime(f, at); });
    const g = this.ctx.createGain();
    g.gain.setValueAtTime(0.0001, t);
    g.gain.linearRampToValueAtTime(v, t + Math.min(0.05, dur * 0.25));
    g.gain.setValueAtTime(v, t + dur * 0.55);
    g.gain.linearRampToValueAtTime(0.0001, t + dur);
    g.connect(this.sfx);
    for (const [f, k] of [[VOWEL[vowel][0], 1], [VOWEL[vowel][1], 0.4]]) {
      const b = this.ctx.createBiquadFilter(), m = this.ctx.createGain();
      b.type = 'bandpass';
      b.frequency.value = f * chest;
      b.Q.value = 4;
      m.gain.value = k;
      o.connect(b).connect(m).connect(g);
    }
    o.start(t);
    o.stop(t + dur + 0.02);
    if (breath) this.noise(t, dur, v * breath, { f: VOWEL[vowel][1], q: 1.2, attack: dur * 0.3 });
  }

  /* ------------------------------------------------ music */

  box(t, f, v) { for (const [m, k, d] of [[1, 1, 1.5], [3.01, 0.22, 0.5], [5.4, 0.08, 0.2]]) this.tone(t, f * m, d, 0.11 * v * k, { bus: this.music }); }
  pluck(t, f, v) { this.tone(t, f, 0.7, 0.13 * v, { type: 'triangle', bus: this.music }); this.tone(t, f * 2, 0.25, 0.035 * v, { bus: this.music }); }
  pulse(t, f, v) { this.tone(t, f, 0.22, 0.16 * v, { type: 'sawtooth', cut: 420, bus: this.music }); this.tone(t, f * 2, 0.16, 0.06 * v, { type: 'triangle', bus: this.music }); }
  pad(t, f, T) {
    for (const [m, v] of [[1, 0.055], [1.5, 0.028], [2.005, 0.02]]) {
      const o = this.ctx.createOscillator(), g = this.ctx.createGain();
      o.type = 'triangle';
      o.frequency.value = f * m;
      g.gain.setValueAtTime(0, t);
      g.gain.linearRampToValueAtTime(v, t + T * 0.3);
      g.gain.linearRampToValueAtTime(0, t + T * 1.12);
      o.connect(g).connect(this.music);
      o.start(t);
      o.stop(t + T * 1.12);
    }
  }

  /* ------------------------------------------------ things */

  tick(t, v, f) { this.noise(t, 0.035, 0.5 * v, { f, q: 7, attack: 0.001 }); this.tone(t, f * 0.7, 0.02, 0.05 * v); }
  chain(t, v) { for (let i = 0; i < 6; i++) this.tone(t + i * 0.035 + this.rnd() * 0.02, 3600 + this.rnd() * 2600, 0.06, 0.035 * v); }
  alarm(t) { for (let i = 0; i < 9; i++) this.tone(t + i * 0.055, i % 2 ? 2350 : 2093, 0.16, 0.06); }
  step(t, v) { this.tone(t, 150, 0.09, 0.3 * v, { to: 60 }); this.noise(t, 0.05, 0.22 * v, { type: 'lowpass', f: 900 }); }
  hop(t) { this.tone(t, 300, 0.16, 0.07, { to: 620, type: 'triangle' }); }
  swish(t, v, dur) { this.noise(t, dur, 0.3 * v, { f: 500, to: 2200, q: 0.9, attack: dur * 0.45 }); }
  sparkle(t, v, n, gap) { [0, 4, 7, 11, 12, 16, 19].slice(0, n).forEach((s, i) => this.tone(t + i * gap, 1568 * 2 ** (s / 12), 0.5, 0.05 * v)); }
  idea(t) { [1319, 1661, 1976, 2637].forEach((f, i) => { this.tone(t + i * 0.055, f, 0.7, 0.075); this.tone(t + i * 0.055, f * 2.76, 0.2, 0.014); }); }
  creak(t, v) { for (let i = 0; i < 9; i++) this.noise(t + i * (0.05 - i * 0.002), 0.03, 0.4 * v, { f: 420 + i * 28, q: 14, attack: 0.002 }); }
  slam(t, v) { this.tone(t, 120, 0.35, 0.55 * v, { to: 38 }); this.noise(t, 0.16, 0.5 * v, { type: 'lowpass', f: 1400, to: 200 }); for (let i = 0; i < 4; i++) this.noise(t + 0.1 + i * 0.05, 0.03, 0.07 * v, { f: 1800 + 500 * this.rnd(), q: 5 }); }
  scrape(t, v) { this.noise(t, 0.3, 0.45 * v, { f: 520, to: 260, q: 0.8, attack: 0.06 }); for (let i = 0; i < 7; i++) this.noise(t + i * 0.036, 0.03, 0.16 * v, { f: 900 + 1500 * this.rnd(), q: 4 }); }
  steel(t, v) { [1180, 2710, 3890, 5230].forEach((f, i) => this.tone(t, f, 0.9 - i * 0.17, (0.05 - i * 0.009) * v)); this.noise(t, 0.05, 0.12 * v, { type: 'highpass', f: 4000 }); }
  clink(t, v) { [2093, 4870, 7340].forEach((f, i) => this.tone(t, f, 1.1 - i * 0.35, (0.085 - i * 0.026) * v, { attack: 0.001 })); }
  slosh(t, v) { this.noise(t, 0.26, 0.13 * v, { f: 500, to: 1100, q: 3, attack: 0.1 }); for (let i = 0; i < 3; i++) this.tone(t + 0.05 + i * 0.07, 420 + 160 * this.rnd(), 0.05, 0.05 * v, { to: 900 }); }
  gulp(t, v) { this.tone(t, 240, 0.09, 0.25 * v, { to: 120 }); this.tone(t + 0.09, 170, 0.1, 0.25 * v, { to: 420 }); }
  coin(t, v) { [2637, 4180, 6640].forEach((f, i) => this.tone(t, f, 1.0 - i * 0.3, (0.1 - i * 0.03) * v, { attack: 0.001 })); }
  splash(t, v) { this.noise(t, 0.5, 0.3 * v, { type: 'lowpass', f: 1900, to: 420, q: 0.8, attack: 0.05 }); for (let i = 0; i < 6; i++) this.tone(t + 0.08 + i * 0.055, 500 + 700 * this.rnd(), 0.05, 0.045 * v, { to: 1300 }); }
  shaker(t, v) { this.noise(t, 0.06, 0.13 * v, { type: 'highpass', f: 5200, attack: 0.02 }); }
  crack(t, v) { for (const [d, f] of [[0, 1500], [0.035, 950], [0.055, 2100]]) this.noise(t + d, 0.025, 0.75 * v, { f, q: 3, attack: 0.001 }); this.tone(t, 190, 0.05, 0.22 * v, { to: 80 }); }
  chatter(t, v, alt) { this.noise(t, 0.022, 0.55 * v, { f: alt ? 2600 : 3300, q: 6, attack: 0.001 }); }
  spin(t, v) { this.tone(t, 5270, 0.05, 0.05 * v, { attack: 0.002 }); }
  catch(t) { this.noise(t, 0.07, 0.6, { type: 'lowpass', f: 1500 }); this.tone(t, 210, 0.07, 0.2, { to: 110 }); this.tone(t, 2637, 0.06, 0.04); }
  jar(t, v) { this.tone(t, 1750 + 260 * this.rnd(), 0.13, 0.08 * v, { attack: 0.001 }); this.tone(t, 3900, 0.06, 0.03 * v); this.noise(t, 0.07, 0.12 * v, { f: 700, q: 3 }); }
  squeak(t, f) { this.tone(t, f, 0.07, 0.05, { to: f * 1.45, type: 'triangle' }); this.tone(t + 0.08, f * 1.4, 0.08, 0.045, { to: f * 0.95, type: 'triangle' }); }
  fanfare(t) { [523, 659, 784].forEach((f, i) => this.tone(t + i * 0.09, f, i === 2 ? 0.7 : 0.16, 0.07, { type: 'triangle' })); }
  crackle(t, v, dur) { const n = Math.round(dur * 9); for (let i = 0; i < n; i++) this.noise(t + this.rnd() * dur, 0.012 + 0.02 * this.rnd(), (0.05 + 0.13 * this.rnd()) * v, { f: 1400 + 3200 * this.rnd(), q: 3, attack: 0.001 }); this.noise(t, dur, 0.025 * v, { type: 'lowpass', f: 320, attack: dur * 0.3 }); }
  blow(t, v, dur) { this.noise(t, dur, 0.42 * v, { f: 900, to: 1700, q: 0.8, attack: dur * 0.3 }); }
  breath(t, v, dur) { this.noise(t, dur, 0.3 * v, { f: 1500, to: 2600, q: 1.2, attack: dur * 0.7 }); }
  hiss(t) { this.noise(t, 0.7, 0.07, { type: 'highpass', f: 4500, attack: 0.03 }); }
  ignite(t) { this.noise(t, 0.4, 0.4, { f: 500, to: 2600, q: 0.7, attack: 0.05 }); this.tone(t, 90, 0.35, 0.22, { to: 170, attack: 0.05 }); }
  bell(t, f, v) { [[0.5, 0.6, 3.2], [1, 1, 2.8], [1.19, 0.5, 2.1], [1.5, 0.3, 1.6], [2, 0.42, 1.5], [2.74, 0.2, 0.9], [4.1, 0.1, 0.5]].forEach(([m, k, d]) => this.tone(t, f * m, d, 0.16 * v * k, { attack: 0.003 })); }
  handbell(t, v) { this.bell(t, 784, 0.35 * v); }
  choir(t, deg, dur, v) {
    const root = 294 * 2 ** ((Math.floor(deg / 7) * 12 + MINOR[((deg % 7) + 7) % 7]) / 12);
    for (const m of [0.5, 1, 1.498]) for (const d of [0.996, 1.004]) {
      const o = this.ctx.createOscillator(), b = this.ctx.createBiquadFilter(), g = this.ctx.createGain();
      o.type = 'sawtooth';
      o.frequency.value = root * m * d;
      b.type = 'bandpass';
      b.frequency.value = 700;
      b.Q.value = 1.6;
      g.gain.setValueAtTime(0, t);
      g.gain.linearRampToValueAtTime(0.028 * v, t + dur * 0.4);
      g.gain.linearRampToValueAtTime(0, t + dur);
      o.connect(b).connect(g).connect(this.sfx);
      o.start(t);
      o.stop(t + dur);
    }
  }
  dread(t, dur) { for (const f of [55, 58.3, 82.4]) this.tone(t, f, dur, 0.17, { type: 'sawtooth', cut: 260, attack: dur * 0.45 }); }
  flap(t, v) { this.noise(t, 0.42, 0.45 * v, { type: 'lowpass', f: 260, to: 900, attack: 0.2 }); this.pages(t + 0.1, 0.6 * v); }
  pages(t, v) { for (let i = 0; i < 7; i++) this.noise(t + i * 0.05 + 0.03 * this.rnd(), 0.05, 0.13 * v, { type: 'highpass', f: 2200 + 1600 * this.rnd(), attack: 0.012 }); }

  /* ------------------------------------------------ voices */

  hum(t, f, dur, bend) { this.sing(t, [f, f * bend], dur, 0.3, 'm', 0.05); }
  say(t, f, dur, bend, vowel) { this.sing(t, [f, f * Math.sqrt(bend) * 1.04, f * bend], dur, 0.3, vowel); }
  gasp(t, f) { this.noise(t, 0.16, 0.22, { f: 1500, to: 3000, q: 1.2, attack: 0.1 }); this.sing(t + 0.06, [f, f * 1.45], 0.15, 0.24, 'a', 0.3); }
  ha(t, f, v) { this.sing(t, [f * 1.1, f * 0.92], 0.12, 0.3 * v, 'a', 0.35); }
  laugh(t, f, n) { for (let i = 0; i < n; i++) this.ha(t + i * 0.15, f * (1 - i * 0.05), 1 - i * 0.12); }
  meow(t, f, dur) { this.sing(t, [f * 0.85, f * 1.35, f * 1.3, f * 1.1, f * 0.75], dur, 0.32, 'e', 0.1); }
  smooch(t, v) { this.noise(t, 0.09, 0.2 * v, { f: 2300, to: 3400, q: 4, attack: 0.05 }); this.tone(t + 0.08, 620, 0.07, 0.2 * v, { to: 1500 }); this.noise(t + 0.1, 0.03, 0.4 * v, { f: 2100, q: 2, attack: 0.001 }); }
  shush(t, v, dur) { this.noise(t, dur, 0.34 * v, { f: 3600, to: 2700, q: 0.9, attack: dur * 0.2 }); }
  yawn(t, f, dur) { this.sing(t, [f * 0.8, f * 1.3, f * 1.15, f * 0.6], dur, 0.26, 'a', 0.4); }
  snore(t, f, dur) { this.noise(t, dur, 0.16, { f: 380, to: 620, q: 5, attack: dur * 0.6 }); this.sing(t, [f, f * 1.1], dur * 0.8, 0.09, 'm', 0); }
  strain(t, f, dur) { this.sing(t, [f, f * 1.08, f * 1.25, f * 1.2], dur, 0.24, 'u', 0.2); }
  sigh(t, f, dur) { this.sing(t, [f * 1.25, f * 0.8], dur, 0.2, 'a', 0.7); }
  hmph(t, f) { this.sing(t, [f * 1.2, f * 0.85], 0.17, 0.36, 'm', 0.1); this.noise(t + 0.13, 0.12, 0.13, { f: 1700, q: 1 }); }
  snort(t, v, dur) { this.noise(t, dur, 0.42 * v, { type: 'lowpass', f: 700, to: 260, attack: dur * 0.25 }); }
  lowing(t, f, dur, v) { this.sing(t, [f * 0.9, f * 1.35, f * 1.3, f * 0.85], dur, 0.75 * v, 'o', 0.12); this.tone(t, f, dur, 0.13 * v, { attack: dur * 0.3 }); }
}
