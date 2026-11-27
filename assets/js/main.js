/* mouseclicktest.net - interactions. No framework, no build. */
(function () {
  "use strict";

  /* Mobile menu */
  var menuBtn = document.querySelector(".menu-btn");
  var nav = document.getElementById("primary-nav");
  if (menuBtn && nav) {
    menuBtn.addEventListener("click", function () {
      nav.classList.toggle("open");
      menuBtn.setAttribute("aria-expanded", nav.classList.contains("open") ? "true" : "false");
    });
  }

  /* Live click test on the homepage */
  var screen = document.getElementById("test-screen");
  if (screen) {
    var clicks = document.getElementById("r-clicks");
    var cps = document.getElementById("r-cps");
    var timer = document.getElementById("r-timer");
    var hint = document.getElementById("test-hint");
    var state = "idle"; /* idle | running | done */
    var count = 0;
    var startTime = 0;
    var ticker = null;

    function render() {
      clicks.textContent = String(count);
    }
    function fmt(ms) {
      return (ms / 1000).toFixed(1);
    }
    function start() {
      state = "running";
      count = 0;
      render();
      cps.innerHTML = "--<small> cps</small>";
      startTime = performance.now();
      timer.textContent = "0.0";
      hint.innerHTML = "Now click as fast as you can for <b>5 seconds</b>.";
      clearInterval(ticker);
      ticker = setInterval(function () {
        var elapsed = performance.now() - startTime;
        timer.textContent = fmt(elapsed);
        if (elapsed >= 5000) {
          clearInterval(ticker);
          finish();
        }
      }, 100);
    }
    function finish() {
      state = "done";
      var secs = (performance.now() - startTime) / 1000;
      var rate = count / secs;
      cps.innerHTML = rate.toFixed(2) + "<small> cps</small>";
      cps.classList.remove("flash");
      void cps.offsetWidth;
      cps.classList.add("flash");
      timer.textContent = secs.toFixed(1);
      hint.innerHTML = "Test complete. Click the screen again to run a new <b>5 second</b> round.";
    }
    screen.addEventListener("pointerdown", function (e) {
      if (e.button !== 0 && e.pointerType === "mouse") { return; }
      e.preventDefault();
      if (state === "idle" || state === "done") {
        start();
        count = 1;
        render();
        return;
      }
      if (state === "running") {
        var elapsed = performance.now() - startTime;
        if (elapsed < 5000) {
          count += 1;
          render();
        }
      }
    });
    /* block the context menu so right clicks stay inside the tool */
    screen.addEventListener("contextmenu", function (e) { e.preventDefault(); });
  }

  /* current year in footer */
  var yr = document.getElementById("year");
  if (yr) { yr.textContent = String(new Date().getFullYear()); }
})();
