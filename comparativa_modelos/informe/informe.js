(function () {
  // Avance de lectura y apartado actual
  var avance = document.querySelector(".avance"), enlaces = [].slice.call(document.querySelectorAll("aside.indice a"));
  var titulos = enlaces.map(function (a) { return document.getElementById(decodeURIComponent(a.hash.slice(1))); });
  function mover() {
    var alto = document.documentElement.scrollHeight - innerHeight, actual = -1;
    avance.style.transform = "scaleX(" + (alto > 0 ? Math.min(1, scrollY / alto) : 0) + ")";
    titulos.forEach(function (t, i) { if (t && t.getBoundingClientRect().top < 120) actual = i; });
    if (alto > 0 && scrollY >= alto - 2) actual = enlaces.length - 1;
    enlaces.forEach(function (a, i) {
      a.classList.toggle("activo", i === actual);
      if (i === actual) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current");
    });
  }
  addEventListener("scroll", mover, { passive: true });
  addEventListener("resize", mover);
  mover();
  // Detalle de cada barra, con ratón o teclado
  document.querySelectorAll(".grafico").forEach(function (fig) {
    var globo = fig.querySelector(".globo");
    fig.querySelectorAll(".barra-dato").forEach(function (g) {
      function ver() {
        globo.textContent = "";
        [["strong", g.dataset.valor], ["span", g.dataset.nombre], ["span", g.dataset.nota]].forEach(function (p) {
          var n = document.createElement(p[0]); n.textContent = p[1]; globo.appendChild(n);
        });
        globo.hidden = false;
        var f = fig.getBoundingClientRect(), m = g.querySelector(".marca").getBoundingClientRect();
        globo.style.left = Math.max(8, Math.min(m.right - f.left + 48, f.width - globo.offsetWidth - 8)) + "px";
        globo.style.top = Math.max(8, m.top - f.top + m.height / 2 - globo.offsetHeight / 2) + "px";
      }
      function ocultar() { globo.hidden = true; }
      g.addEventListener("pointerenter", ver); g.addEventListener("focus", ver);
      g.addEventListener("pointerleave", ocultar); g.addEventListener("blur", ocultar);
    });
  });
})();
