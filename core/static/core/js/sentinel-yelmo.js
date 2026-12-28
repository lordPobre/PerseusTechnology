/* El yelmo de Sentinel XO en 3D, en la portada de /sentinel-xo/. Es el mismo del ingreso de Sentinel (sx-yelmo.js).

   WebGL directo, sin librerías. Mira hacia el cursor y su visera toma el color del estado elegido (data-estado de la
   sección). Se cuida solo: sin tarjeta gráfica, o si al equipo le cuesta, queda la imagen fija (img/sentinel-yelmo-*).
   Se detiene fuera de pantalla, tras 2 minutos sin uso y con «reducir movimiento» activado en el sistema. */
(function () {
  "use strict";
  var cv = document.getElementById("yelmo");
  if (!cv) return;
  var stage = cv.closest("[data-estado]"), vertical = matchMedia("(max-width: 1023px)"), quieto = matchMedia("(prefers-reduced-motion: reduce)");
  // Sin 3D queda una imagen fija por estado, y solo entonces se descarga
  var foto = null;
  function sinDibujo() {
    if (!foto) { foto = new Image(); foto.alt = ""; cv.parentNode.appendChild(foto); }
    foto.src = cv.getAttribute("data-" + (stage.getAttribute("data-estado") || "calma"));
    stage.classList.add("sin-3d");
  }
  new MutationObserver(function () { if (foto) sinDibujo(); }).observe(stage, { attributes: true, attributeFilter: ["data-estado"] });

  // failIfMajorPerformanceCaveat: sin tarjeta gráfica lo dibujaría el procesador, y no vale la pena.
  var g = null;
  try { g = cv.getContext("webgl2", { antialias: true, alpha: false, powerPreference: "low-power", failIfMajorPerformanceCaveat: true }); } catch (e) { /* queda la imagen */ }
  if (!g) { sinDibujo(); return; }

  // ── Geometría: los puntos del logo, con profundidad ─────────────────
  function dot(a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
  function cross(a, b) { return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; }
  function norm(a) { var l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; }
  function sub(a, b) { return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]; }
  function add(a, b, k) { return [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k]; }

  function casco() {
    var S = 14, V = function (x, y, z) { return [(x - 32) / S, (31 - y) / S, z / S]; };
    var P = { T: V(32, 1, 3), A: V(55, 13, -7), C: V(50.6, 21, 3.5), D: V(32, 29, 17.5), X: V(42.5, 15.2, 10.5), E: V(49.4, 30.4, 4.5), B: V(57, 41, -7),
              F: V(33.9, 61.33, 8), G: V(33.09, 37.9, 18.2), K: V(47, 45, 6), Q: V(32, 4, -26), R: V(52, 15, -24), U: V(54, 39, -19), W: V(34, 54, -10) };
    var placas = ["TAX", "ACX", "XCD", "TXD", "ABEC", "EBK", "KBF", "EKG", "GKF", "TQRA", "ARUB", "BUWF"], out = [];
    function normal(v) { var n = [0, 0, 0]; for (var i = 1; i < v.length - 1; i++) n = add(n, cross(sub(v[i], v[0]), sub(v[i + 1], v[0])), 1); return norm(n); }
    function haciaAfuera(v) { var c = [0, 0, 0]; v.forEach(function (q) { c = add(c, q, 1 / v.length); }); return dot(normal(v), sub(c, [0, 0, -0.4])) < 0 ? v.slice().reverse() : v; }
    function encoge(v, d) {
      return v.map(function (q, i) {
        var a = norm(sub(v[(i + v.length - 1) % v.length], q)), b = norm(sub(v[(i + 1) % v.length], q)), s = Math.sqrt(Math.max(0.02, (1 - dot(a, b)) / 2));
        return add(q, norm(add(a, b, 1)), d / s);
      });
    }
    // k: 0 cara, 1 bisel, 2 interior, 3 visera
    function tri(a, b, c, k) { var n = norm(cross(sub(b, a), sub(c, a))); [a, b, c].forEach(function (v) { out.push(v[0], v[1], v[2], n[0], n[1], n[2], k); }); }
    placas.forEach(function (s) {
      var q = s.split("").map(function (c) { return P[c]; });
      [q, q.map(function (v) { return [-v[0], v[1], v[2]]; }).reverse()].forEach(function (v) {
        v = haciaAfuera(v);
        var n = normal(v), borde = encoge(v, 0.020), cara = encoge(v, 0.052).map(function (p) { return add(p, n, 0.034); });
        var canto = borde.map(function (p) { return add(p, n, -0.16); }), dentro = v.map(function (p) { return add(p, n, -0.13); }), i, j;
        for (i = 1; i < v.length - 1; i++) { tri(cara[0], cara[i], cara[i + 1], 0); tri(dentro[0], dentro[i], dentro[i + 1], 2); }
        for (i = 0; i < v.length; i++) {
          j = (i + 1) % v.length;
          tri(borde[i], borde[j], cara[j], 1); tri(borde[i], cara[j], cara[i], 1);
          tri(canto[i], canto[j], borde[j], 2); tri(canto[i], borde[j], borde[i], 2);
        }
      });
    });
    var z = [V(15.9, 23.1, 0.8), V(32, 31.1, 15.6), V(48.1, 23.1, 0.8), V(46.9, 28.3, 1.4), V(32, 36.3, 15.9), V(17.1, 28.3, 1.4)];
    tri(z[0], z[5], z[4], 3); tri(z[0], z[4], z[1], 3); tri(z[1], z[4], z[3], 3); tri(z[1], z[3], z[2], 3);
    return { datos: new Float32Array(out), n: out.length / 7,
             visera: [add(z[0], z[5], 1), add(z[1], z[4], 1), add(z[2], z[3], 1)].map(function (p) { return [p[0] / 2, p[1] / 2, p[2] / 2]; }) };
  }

  // ── Sombreado ───────────────────────────────────────────────────────
  function programa(vs, fs, attrs) {
    var p = g.createProgram(), u = {};
    [[g.VERTEX_SHADER, vs], [g.FRAGMENT_SHADER, fs]].forEach(function (q) {
      var s = g.createShader(q[0]);
      g.shaderSource(s, "#version 300 es\nprecision highp float;\n" + q[1]); g.compileShader(s);
      if (!g.getShaderParameter(s, g.COMPILE_STATUS)) throw new Error(g.getShaderInfoLog(s) || "sombreador");
      g.attachShader(p, s);
    });
    attrs.forEach(function (n, i) { g.bindAttribLocation(p, i, n); });
    g.linkProgram(p);
    if (!g.getProgramParameter(p, g.LINK_STATUS)) throw new Error(g.getProgramInfoLog(p) || "programa");
    for (var i = 0, n = g.getProgramParameter(p, g.ACTIVE_UNIFORMS); i < n; i++) { var nm = g.getActiveUniform(p, i).name; u[nm] = g.getUniformLocation(p, nm); }
    return { p: p, u: u };
  }
  var ARMADURA_V = `in vec3 p; in vec3 n; in float k; uniform mat4 m, r; out vec3 w, q; flat out vec3 f; flat out float t;
    void main(){ vec4 a = r * vec4(p, 1.); w = a.xyz; q = p; f = mat3(r) * n; t = k; gl_Position = m * a; }`;
  var ARMADURA_F = `in vec3 w, q; flat in vec3 f; flat in float t; uniform vec3 eye, luz, va, vb, vc; uniform float sw; out vec4 o;
    // caja: un panel de luz del estudio visto en el reflejo
    float caja(vec3 d, vec3 c, vec3 u, vec3 v, vec2 h, float s){ float z = dot(d, c); if(z <= 0.) return 0.; vec3 x = d / z;
      vec2 b = abs(vec2(dot(x, u), dot(x, v))) - h; return (1. - smoothstep(0., s, b.x)) * (1. - smoothstep(0., s, b.y)); }
    float seg(vec3 a, vec3 b, vec3 x, out float u){ vec3 d = b - a; u = clamp(dot(x - a, d) / dot(d, d), 0., 1.); return length(x - a - d * u); }
    vec3 estudio(vec3 d){
      vec3 c = vec3(.010, .016, .028) + vec3(.02, .034, .06) * smoothstep(-.4, 1., d.y), a, u, v;
      a = normalize(vec3(.75, .75, .35));  u = normalize(cross(vec3(0, 1, 0), a)); v = cross(a, u); c += vec3(.78, .88, 1.) * 1.25 * caja(d, a, u, v, vec2(.10, .62), .75);
      a = normalize(vec3(-.95, .30, .10)); u = normalize(cross(vec3(0, 1, 0), a)); v = cross(a, u); c += vec3(.50, .68, .92) * .95 * caja(d, a, u, v, vec2(.05, 1.), .50);
      a = normalize(vec3(.05, .9, .75));   u = normalize(cross(vec3(1, 0, 0), a)); v = cross(a, u); c += vec3(.66, .79, .95) * .40 * caja(d, a, u, v, vec2(.03, 1.5), .55);
      a = normalize(vec3(.1, -.8, .55));   u = normalize(cross(vec3(1, 0, 0), a)); v = cross(a, u); c += luz * .10 * caja(d, a, u, v, vec2(.5, .9), .6);
      return c; }
    void main(){ vec3 n = normalize(f), v = normalize(eye - w);
      if(t > 2.5){ // la visera, con la luz que la recorre
        float x = q.x / 1.15, mid = (31. - 33.7) / 14. + abs(q.x) * .5125, dy = (q.y - mid) / .17, z = (x - sw) / .30, s = exp(-z * z), c = exp(-dy * dy * 2.2);
        float bo = smoothstep(1.02, .90, abs(x)) * smoothstep(1.06, .80, abs(dy));
        vec3 e = luz * (.30 + .62 * c) * mix(.55, 1., bo) + luz * s * c + vec3(1) * s * c * .80; o = vec4(1. - exp(-e * 1.5), 1.); return; }
      if(dot(n, v) < 0.) n = -n;
      float fr = pow(1. - max(dot(n, v), 0.), 4.), u1, u2; vec3 c = estudio(reflect(-v, n)) * mix(vec3(.40, .44, .50), vec3(1.), fr);
      float d1 = seg(va, vb, w, u1), d2 = seg(vb, vc, w, u2); bool iz = d1 < d2; float d = min(d1, d2), x = iz ? u1 - 1. : u2;
      vec3 pv = iz ? mix(va, vb, u1) : mix(vb, vc, u2), l = normalize(pv + vec3(0., 0., .25) - w), h = normalize(l + v);
      c += luz * (.45 + 1.1 * exp(-pow((x - sw) / .42, 2.))) / (.05 + d * d * 5.5) * (.050 * (max(dot(n, l), 0.) + .10) + .30 * pow(max(dot(n, h), 0.), 42.));
      if(t > .5 && t < 1.5) c = c * 1.7 + vec3(.010, .018, .03);
      if(t > 1.5) c *= .035;
      c *= .78 + .22 * smoothstep(-2.2, 1.2, w.y); c = mix(c, vec3(dot(c, vec3(.25, .6, .15))), .10); o = vec4(pow(1. - exp(-c * 1.45), vec3(.94)), 1.); }`;
  // El aire: fondo (modo 0) y resplandor de la visera por encima (modo 1), con un grano mínimo para que no se marquen franjas
  var AIRE_V = "in vec2 p; out vec2 v; void main(){ v = p; gl_Position = vec4(p, 0., 1.); }";
  var AIRE_F = `in vec2 v; uniform vec2 a, b, c, res; uniform vec3 luz; uniform float sw, modo, tm, al; out vec4 o;
    float sg(vec2 x, vec2 a, vec2 b, out float u){ vec2 d = b - a; u = clamp(dot(x - a, d) / dot(d, d), 0., 1.); return length(x - a - d * u); }
    float rn(vec2 q){ return fract(sin(dot(q, vec2(12.9898, 78.233))) * 43758.5453); }
    void main(){ vec2 s = vec2(res.x / res.y, 1.), x = v * s; float u1, u2, d1 = sg(x, a * s, b * s, u1), d2 = sg(x, b * s, c * s, u2), d = min(d1, d2) / al, k = d1 < d2 ? u1 - 1. : u2;
      float f = .5 + .9 * exp(-pow((k - sw) / .55, 2.)), gr = (rn(gl_FragCoord.xy + fract(tm) * 61.) - .5) / 255. * 1.6;
      if(modo < .5){ vec3 z = mix(vec3(.030, .052, .092), vec3(.012, .018, .030), smoothstep(0., 1.7, length(x - (b * s + vec2(.15, .25))))); o = vec4(z + luz * .055 * exp(-d * 1.3) * f + gr, 1.); }
      else o = vec4(luz * f * (.30 * exp(-d * 9.) + .085 * exp(-d * 2.6)) + gr, 1.); }`;

  var modelo = casco(), acero, aire, vaCasco, vaTodo;
  try {
    acero = programa(ARMADURA_V, ARMADURA_F, ["p", "n", "k"]);
    aire = programa(AIRE_V, AIRE_F, ["p"]);
  } catch (e) { sinDibujo(); return; }
  vaCasco = g.createVertexArray(); g.bindVertexArray(vaCasco); g.bindBuffer(g.ARRAY_BUFFER, g.createBuffer()); g.bufferData(g.ARRAY_BUFFER, modelo.datos, g.STATIC_DRAW);
  [[3, 0], [3, 12], [1, 24]].forEach(function (q, i) { g.enableVertexAttribArray(i); g.vertexAttribPointer(i, q[0], g.FLOAT, false, 28, q[1]); });
  vaTodo = g.createVertexArray(); g.bindVertexArray(vaTodo); g.bindBuffer(g.ARRAY_BUFFER, g.createBuffer()); g.bufferData(g.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), g.STATIC_DRAW);
  g.enableVertexAttribArray(0); g.vertexAttribPointer(0, 2, g.FLOAT, false, 0, 0);

  // ── Cámara ──────────────────────────────────────────────────────────
  function perspectiva(f, a, n, r) { var t = 1 / Math.tan(f / 2), k = 1 / (n - r); return [t / a, 0, 0, 0, 0, t, 0, 0, 0, 0, (r + n) * k, -1, 0, 0, 2 * r * n * k, 0]; }
  function por(a, b) { var o = [], i, j, k, s; for (i = 0; i < 4; i++) for (j = 0; j < 4; j++) { for (s = 0, k = 0; k < 4; k++) s += a[k * 4 + j] * b[i * 4 + k]; o[i * 4 + j] = s; } return o; }
  function mirar(e, c) {
    var z = norm(sub(e, c)), x = norm(cross([0, 1, 0], z)), y = cross(z, x);
    return [x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0, -dot(x, e), -dot(y, e), -dot(z, e), 1];
  }
  function suave(x) { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); }

  var LUZ = { calma: [0.37, 0.85, 1], atencion: [1, 0.66, 0.24], critico: [1, 0.30, 0.38] };
  function meta() { return LUZ[stage.getAttribute("data-estado")] || LUZ.calma; }
  var luz = meta().slice();

  var ojo = { x: 0, y: 0, tx: 0, ty: 0 }, escala = 1.75;
  function medida() {
    var w = cv.clientWidth, h = cv.clientHeight, d = Math.min(window.devicePixelRatio || 1, escala, Math.sqrt(3.2e6 / Math.max(1, w * h)));
    w = Math.max(1, Math.round(w * d)); h = Math.max(1, Math.round(h * d));
    if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; }
    g.viewport(0, 0, w, h);
    return w / h;
  }
  function dibuja(t) {
    var as = medida(), alto = vertical.matches;                                      // alto: teléfono, el casco va arriba
    var yaw = (alto ? -0.10 : -0.36) + ojo.x * 0.34 + Math.sin(t * 0.23) * 0.05, pit = -0.02 - ojo.y * 0.13 + Math.sin(t * 0.31) * 0.018;
    var cy = Math.cos(yaw), sy = Math.sin(yaw), cx = Math.cos(pit), sx = Math.sin(pit), R = [cy, sx * sy, -cx * sy, 0, 0, cx, sx, 0, sy, -sx * cy, cx * cy, 0, 0, 0, 0, 1];
    var eye = [0, -0.05, alto ? 5.6 : 7.1], pj = perspectiva(0.62, as, 0.1, 40);
    pj[8] -= alto ? 0 : 0.10; pj[9] += alto ? 0.10 : 0.03;
    var M = por(pj, mirar(eye, [0, -0.05, 0]));
    var c = t % 7, sw = c < 3 ? -1.25 + 2.5 * suave((c - 0.4) / 2.6) : 1.25 - 2.5 * suave((c - 3.6) / 2.6);
    var W = modelo.visera.map(function (p) { return [0, 1, 2].map(function (i) { return R[i] * p[0] + R[4 + i] * p[1] + R[8 + i] * p[2]; }); });
    var N = W.map(function (p) { var q = [0, 1, 3].map(function (i) { return M[i] * p[0] + M[4 + i] * p[1] + M[8 + i] * p[2] + M[12 + i]; }); return [q[0] / q[2], q[1] / q[2]]; });
    function pasada(modo) {
      var u = aire.u; g.useProgram(aire.p); g.bindVertexArray(vaTodo);
      g.uniform2fv(u.a, N[0]); g.uniform2fv(u.b, N[1]); g.uniform2fv(u.c, N[2]); g.uniform2f(u.res, cv.width, cv.height); g.uniform3fv(u.luz, luz);
      g.uniform1f(u.sw, sw); g.uniform1f(u.modo, modo); g.uniform1f(u.tm, t); g.uniform1f(u.al, 1); g.drawArrays(g.TRIANGLES, 0, 3);
    }
    g.clear(g.DEPTH_BUFFER_BIT); g.disable(g.DEPTH_TEST); g.disable(g.BLEND); pasada(0);
    g.enable(g.DEPTH_TEST); g.useProgram(acero.p); g.bindVertexArray(vaCasco); var u = acero.u;
    g.uniformMatrix4fv(u.m, false, M); g.uniformMatrix4fv(u.r, false, R); g.uniform3fv(u.eye, eye); g.uniform3fv(u.luz, luz);
    g.uniform3fv(u.va, W[0]); g.uniform3fv(u.vb, W[1]); g.uniform3fv(u.vc, W[2]); g.uniform1f(u.sw, sw); g.drawArrays(g.TRIANGLES, 0, modelo.n);
    g.disable(g.DEPTH_TEST); g.enable(g.BLEND); g.blendFunc(g.ONE, g.ONE); pasada(1);
  }

  // ── Hacia dónde mira ────────────────────────────────────────────────
  stage.addEventListener("pointermove", function (e) {
    activo();
    if (e.pointerType === "touch") return;
    var s = cv.getBoundingClientRect();
    ojo.tx = Math.max(-1.4, ((e.clientX - s.left) / s.width) * 2 - 1); ojo.ty = 1 - ((e.clientY - s.top) / s.height) * 2;
  });
  stage.addEventListener("pointerleave", function () { ojo.tx = 0; ojo.ty = 0; });
  new MutationObserver(function () { if (quieto.matches || rendido) { luz = meta().slice(); fijo(); } else activo(); }).observe(stage, { attributes: true, attributeFilter: ["data-estado"] });

  // ── Bucle ───────────────────────────────────────────────────────────
  var t = 0, antes = 0, marco = 0, uso = 0, cuenta = 0, tramo = -0.5, rendido = false, visible = true;
  function paso(ahora) {
    marco = 0;
    var dt = antes ? (ahora - antes) / 1000 : 0.016;
    if (dt < 0.012) { sigue(); return; }          // pantallas de 120 Hz o más: con 60 basta
    antes = ahora;
    if (dt < 1) { cuenta++; tramo += dt; }
    if (tramo > 1.2) {                            // ¿le cuesta a este equipo? Menos detalle y, si no basta, se queda quieto
      var porSegundo = cuenta / tramo;
      if (porSegundo < 10 || (porSegundo < 24 && escala <= 0.7)) rendido = true;
      else if (porSegundo < 24) escala = escala > 1 ? 1 : 0.7;
      cuenta = tramo = 0;
    }
    dt = Math.min(dt, 0.1); t += dt;
    var k = 1 - Math.exp(-dt * 3.2); ojo.x += (ojo.tx - ojo.x) * k; ojo.y += (ojo.ty - ojo.y) * k;
    var m = meta(), kl = 1 - Math.exp(-dt * 6); luz = luz.map(function (c, i) { return c + (m[i] - c) * kl; });
    dibuja(t);
    if (!rendido && ahora - uso < 120000) sigue();
  }
  function sigue() { if (!marco && visible && !quieto.matches && !rendido) marco = requestAnimationFrame(paso); }
  function activo() { uso = performance.now(); if (!marco) { antes = 0; sigue(); } }
  function fijo() { if (!marco) dibuja(t || 1.9); }                                 // redibuja sin mover nada

  cv.addEventListener("webglcontextlost", function (e) { e.preventDefault(); rendido = true; cancelAnimationFrame(marco); marco = 0; cv.classList.remove("listo"); sinDibujo(); });
  window.addEventListener("resize", function () { if (!stage.classList.contains("sin-3d")) fijo(); });
  if (quieto.addEventListener) quieto.addEventListener("change", function () { if (quieto.matches) { cancelAnimationFrame(marco); marco = 0; } else activo(); });
  t = quieto.matches ? 1.9 : 0;
  if ("IntersectionObserver" in window) new IntersectionObserver(function (es) { visible = es[0].isIntersecting; if (visible) activo(); }).observe(cv);
  dibuja(t); cv.classList.add("listo"); activo();
})();
