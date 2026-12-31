/* p09 : August. The one with the parasol stands in front of the light, not under it: cut out of the picture (p09-f.webp, the colours multiplied by alpha) and laid over the shadow play again, as long as that is alight */
const HEAD = '#version 300 es\nprecision highp float;precision highp int;\n', BOX = [214, 438, 200, 218], NEAR = .49;   // (NEAR: how much this place of the picture leans, see pic() in gl.js)
const ME = [HEAD + 'layout(location=0) in vec2 q;uniform vec4 box;out vec2 v;void main(){v=q*.5+.5;vec2 p=box.xy+v*box.zw;gl_Position=vec4(p.x/640.-1.,1.-p.y/360.,0.,1.);}', HEAD + 'in vec2 v;uniform sampler2D F;uniform float k;out vec4 o;void main(){vec4 c=texture(F,v);o=vec4(min(c.rgb,c.a),c.a)*k;}'];
export default {
  programs: { me: ME },
  front(K, S, a) {
    const t = K.still('p09-f'), k = a * K.smooth(K.span(K.r, .3, .6)); if (!t || k <= .004) return;
    const u = K.use('me', true), l = K.lean; K.tex(u.F, 0, t); K.gl.uniform4f(u.box, BOX[0] - l[0] * NEAR, BOX[1] - l[1] * NEAR, BOX[2], BOX[3]); K.gl.uniform1f(u.k, k); K.gl.drawArrays(K.gl.TRIANGLE_STRIP, 0, 4);
  }
};
