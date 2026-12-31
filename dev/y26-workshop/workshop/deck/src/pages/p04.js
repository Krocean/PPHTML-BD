/* p04 : March. Seven people come out of the light of the gate (1.2 s) and dance, eight beats over and over (c04-seven, from scenes/p04/seven.py). */
const BOX = [672, 440, 1016, 668]; let near = null;
export default {
  live(K, S, a) { near = near ?? K.depthAt(845, 598); if (K.r > .15) K.film('seven', BOX, { half: 2, soft: 0, z: near, a }); }
};
