// Copy buttons + search/filter on the index. No dependencies.
(function () {
  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) return navigator.clipboard.writeText(text);
    return new Promise(function (resolve, reject) {
      var ta = document.createElement("textarea");
      ta.value = text; ta.setAttribute("readonly", ""); ta.style.position = "fixed"; ta.style.opacity = "0";
      document.body.appendChild(ta); ta.select();
      try { document.execCommand("copy") ? resolve() : reject(); } catch (e) { reject(e); }
      document.body.removeChild(ta);
    });
  }
  document.addEventListener("click", function (ev) {
    var btn = ev.target.closest("button.copy");
    if (!btn) return;
    ev.preventDefault();
    var old = btn.textContent;
    copyText(btn.getAttribute("data-copy")).then(function () {
      btn.textContent = "Kopyalandı ✓"; btn.classList.add("done");
    }, function () {
      btn.textContent = "Kopyalanamadı";
    }).then(function () {
      setTimeout(function () { btn.textContent = old; btn.classList.remove("done"); }, 1600);
    });
  });

  var q = document.getElementById("q");
  var cards = document.getElementById("cards");
  if (!q || !cards) return;
  var cat = "";
  var fold = function (s) {
    return s.toLocaleLowerCase("tr").replace(/ı/g, "i").replace(/ğ/g, "g").replace(/ü/g, "u")
      .replace(/ş/g, "s").replace(/ö/g, "o").replace(/ç/g, "c").replace(/İ/g, "i");
  };
  var items = Array.prototype.map.call(cards.children, function (li) {
    return { el: li, q: fold(li.getAttribute("data-q")), cat: li.getAttribute("data-cat") };
  });
  function apply() {
    var words = fold(q.value.trim()).split(/\s+/).filter(Boolean);
    var shown = 0;
    items.forEach(function (it) {
      var ok = (!cat || it.cat === cat) && words.every(function (w) { return it.q.indexOf(w) !== -1; });
      it.el.hidden = !ok; if (ok) shown++;
    });
    document.getElementById("count").textContent = shown + " ipucu";
    document.getElementById("empty").hidden = shown !== 0;
  }
  q.addEventListener("input", apply);
  document.querySelectorAll(".chip").forEach(function (chip) {
    chip.addEventListener("click", function () {
      document.querySelectorAll(".chip").forEach(function (c) { c.classList.remove("on"); });
      chip.classList.add("on"); cat = chip.getAttribute("data-cat"); apply();
    });
  });
  var param = new URLSearchParams(location.search).get("q");
  if (param) { q.value = param; }
  apply();
})();
