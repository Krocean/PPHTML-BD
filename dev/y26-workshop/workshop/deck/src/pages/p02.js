/* p02 : January. Cocoa powder in the air, light from behind on the right, the breath of the people in the line. */
const LINE = [[95, 548, 10, 8], [150, 556, 14, 8], [215, 548, 20, 8], [285, 566, 26, 10], [360, 600, 30, 12], [430, 586, 30, 12], [505, 570, 30, 10], [580, 560, 26, 10], [640, 566, 16, 8]];
export default { uses: ['glow', 'rays'],
  tapSound: 's-crunch',
  live(K, S, a) {
    K.rays({ x: 1210, y: -80, dir: 142, spread: 34, len: 1150, near: 120, n: 7, color: [1, .72, .42], a: .2 * a });
    K.parts({ kind: 'dust', n: 260, box: [-20, 300, 1300, 740], v: [-9, -3], swirl: 16, curl: .009, turn: .35, size: [.8, 2.6], z: [.1, .7], cover: true, color: '#a8683a', color2: '#5a3018', a: .8 * a, seed: 3 });
    K.parts({ kind: 'dot', n: 90, box: [-60, -40, 1340, 760], v: [-14, -5], swirl: 26, turn: .3, size: [2, 7], z: [.7, 1], blur: 2.2, color: '#d8904e', color2: '#6e3b1c', a: .5 * a, seed: 5 });
    K.parts({ kind: 'puff', n: 26, at: LINE, life: 2.6, v: [-5, -11], g: -2, spread: 3, swirl: 3, size: [7, 15], z: .8, near: 1, color: '#e8d6c2', color2: '#b8a08c', a: .16 * a, rise: .12, fall: .3, seed: 9 });
  },
  /** a bite: crumbs of kadaif fly out of the cookie, cocoa rises after them */
  tap(K, S, x, y, t) {
    const at = [[x, y, 26, 26]], one = { at, burst: true, t, z: .9, near: 1, hush: 0 };
    K.glow(x, y, 120 + 260 * t, [1, .74, .34], .5 * Math.exp(-t * 7));
    K.parts({ ...one, kind: 'paper', n: 170, life: 1.9, v: [0, -120], g: 760, spread: 330, size: [1.6, 5.5], streak: 0, color: '#ffc861', color2: '#a86a1c', a: 1, rise: .01, fall: .8, seed: 71 });
    K.parts({ ...one, kind: 'drop', n: 160, life: 1.5, v: [0, -170], g: 820, spread: 420, size: [1.6, 3.4], streak: .035, color: '#ffe09a', color2: '#c98a2a', a: 1, rise: .01, fall: .75, seed: 72 });
    K.parts({ ...one, kind: 'puff', n: 70, life: 3.2, v: [8, -40], g: -7, spread: 105, swirl: 14, curl: .01, size: [40, 130], color: '#c98f60', color2: '#8a5632', a: 1, rise: .04, fall: .15, seed: 73 });
  }
};
