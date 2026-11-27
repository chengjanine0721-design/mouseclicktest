/* mouseclicktest.net - blog collection filtering. No framework, no build. */
(function () {
  "use strict";

  var grid = document.getElementById("blog-grid");
  if (!grid) { return; }

  var cards = Array.prototype.slice.call(grid.querySelectorAll(".bcard"));
  var search = document.getElementById("blog-search");
  var empty = document.getElementById("blog-empty");
  var pills = Array.prototype.slice.call(document.querySelectorAll(".bf-pill"));
  var activeCat = "all";

  function apply() {
    var term = search ? search.value.trim().toLowerCase() : "";
    var shown = 0;
    cards.forEach(function (card) {
      var catOk = activeCat === "all" || card.getAttribute("data-cat") === activeCat;
      var title = (card.getAttribute("data-title") || "").toLowerCase();
      var body = card.textContent.toLowerCase();
      var textOk = !term || title.indexOf(term) !== -1 || body.indexOf(term) !== -1;
      var visible = catOk && textOk;
      card.hidden = !visible;
      if (visible) { shown += 1; }
    });
    if (empty) { empty.hidden = shown !== 0; }
  }

  if (search) {
    search.addEventListener("input", apply);
  }

  pills.forEach(function (pill) {
    pill.addEventListener("click", function () {
      activeCat = pill.getAttribute("data-cat") || "all";
      pills.forEach(function (p) { p.classList.remove("is-active"); });
      pill.classList.add("is-active");
      apply();
    });
  });
})();
