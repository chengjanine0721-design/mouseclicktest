/* mouseclicktest.net - tool page interactions. No framework, no upload. */
(function () {
  "use strict";

  var kind = document.body.getAttribute("data-tool");
  if (!kind) { return; }

  function $(id) { return document.getElementById(id); }
  function fmt(n, d) { return Number(n).toFixed(d === undefined ? 1 : d); }
  function setText(id, value) { var el = $(id); if (el) { el.textContent = value; } }
  function setHTML(id, value) { var el = $(id); if (el) { el.innerHTML = value; } }
  /* Set a large readout. Passing null or "--" shows the waiting state, which
     draws as a small muted dash rather than two hyphens at full display size:
     at 4.2rem the glyphs merge into one solid bar that reads as a redaction. */
  function setReadout(id, value) {
    var el = $(id);
    if (!el) { return; }
    var empty = value === null || value === undefined || value === "--" || value === "";
    el.innerHTML = empty ? "&#8211;" : value;
    el.classList.toggle("is-empty", empty);
  }
  function flash(id) {
    var el = $(id);
    if (!el) { return; }
    el.classList.remove("flash");
    void el.offsetWidth;
    el.classList.add("flash");
  }

  /* ---------------- DPI checker ---------------- */
  if (kind === "dpi") {
    var pxX = 0, pxY = 0, last = null, runningDpi = false, runs = 0;

    function presetLabel() {
      var s = $("ref-preset");
      if (!s) { return ""; }
      var opt = s.options[s.selectedIndex];
      return opt ? opt.textContent : "";
    }

    function dpiUpdate() {
      var mm = parseFloat(($("ref-mm") || {}).value);
      setText("r-cond", presetLabel());
      if (mm > 0 && (pxX + pxY) > 0) {
        var inch = mm / 25.4;
        var dpiX = pxX / inch;
        var dpiY = pxY / inch;
        var dpi = (dpiX + dpiY) / 2;
        setReadout("r-dpi", fmt(dpi, 0));
        setText("r-dpi-x", fmt(dpiX, 0));
        setText("r-dpi-y", fmt(dpiY, 0));
        var dev = dpiX && dpiY ? Math.abs(dpiX - dpiY) / Math.max(dpiX, dpiY) * 100 : 0;
        setText("r-dev", fmt(dev, 0) + "%");
        setText("r-runs", String(runs));
        var bar = $("dpi-dev-bar");
        if (bar) { bar.style.width = Math.min(100, dev) + "%"; }
        var badge = $("dpi-state");
        if (badge) {
          if (dev < 5) { badge.textContent = "consistent"; badge.className = "verdict ok"; }
          else if (dev < 15) { badge.textContent = "minor deviation"; badge.className = "verdict warn"; }
          else { badge.textContent = "uneven tracking"; badge.className = "verdict fail"; }
        }
      }
    }
    document.addEventListener("pointermove", function (e) {
      if (!runningDpi || !last) { last = { x: e.clientX, y: e.clientY }; return; }
      pxX += Math.abs(e.clientX - last.x);
      pxY += Math.abs(e.clientY - last.y);
      last = { x: e.clientX, y: e.clientY };
      dpiUpdate();
    });
    $("btn-dpi-start") && $("btn-dpi-start").addEventListener("click", function () {
      runningDpi = !runningDpi;
      this.textContent = runningDpi ? "Stop measuring" : "Start measuring";
      setText("dpi-hint", runningDpi ? "Move the mouse across the full reference length now." : "Measurement stopped. Enter the reference length to see the result.");
      if (runningDpi) {
        pxX = 0; pxY = 0; last = null; runs += 1;
        setReadout("r-dpi", "--"); setText("r-dpi-x", "--"); setText("r-dpi-y", "--"); setText("r-dev", "--");
        setText("r-runs", String(runs)); setText("r-cond", presetLabel());
        var badge = $("dpi-state"); if (badge) { badge.textContent = "measuring"; badge.className = "verdict warn"; }
      } else {
        dpiUpdate();
      }
    });
    $("ref-mm") && $("ref-mm").addEventListener("input", dpiUpdate);
    $("ref-preset") && $("ref-preset").addEventListener("change", function () {
      $("ref-mm").value = this.value;
      dpiUpdate();
    });
    setText("r-cond", presetLabel());
  }

  /* ---------------- Polling rate ---------------- */
  if (kind === "poll") {
    var events = 0, pollStart = 0, pollOn = false, pollTimer = null, samples = [];

    function pollFinish() {
      pollOn = false;
      clearInterval(pollTimer);
      var secs = (performance.now() - pollStart) / 1000;
      var rate = events / secs;
      samples.push(rate);
      setText("r-hz", fmt(rate, 0));
      setText("r-events", String(events));
      setText("r-span", fmt(secs, 1) + " s");
      setText("poll-hint", "Sampling finished. Move continuously for a steadier reading.");
      var badge = $("poll-verdict");
      if (badge) {
        if (rate >= 800) { badge.textContent = "high report rate"; badge.className = "verdict ok"; }
        else if (rate >= 300) { badge.textContent = "mid report rate"; badge.className = "verdict warn"; }
        else { badge.textContent = "low or merged events"; badge.className = "verdict fail"; }
      }
    }
    $("btn-poll") && $("btn-poll").addEventListener("click", function () {
      events = 0; samples = []; pollOn = true;
      pollStart = performance.now();
      setText("r-hz", "--"); setText("r-events", "0"); setText("r-span", "0.0 s");
      setText("poll-hint", "Keep the mouse moving inside the box for 3 seconds.");
      var badge = $("poll-verdict"); if (badge) { badge.textContent = "sampling"; badge.className = "verdict warn"; }
      clearInterval(pollTimer);
      pollTimer = setInterval(function () {
        var elapsed = performance.now() - pollStart;
        setText("r-span", fmt(elapsed / 1000, 1) + " s");
        setText("r-events", String(events));
        if (elapsed >= 3000) { pollFinish(); }
      }, 100);
    });
    var pollBox = $("poll-box");
    pollBox && pollBox.addEventListener("mousemove", function () { if (pollOn) { events += 1; } });
  }

  /* ---------------- Scroll wheel ---------------- */
  if (kind === "wheel") {
    var steps = 0, up = 0, down = 0, maxDelta = 0, rev = 0;
    var dir = 0, runLen = 0, lastDirT = 0;
    var wheelBox = $("wheel-box");
    function wheelVerdict() {
      var badge = $("wheel-verdict");
      if (!badge) { return; }
      if (steps === 0) { badge.textContent = "standby"; badge.className = "verdict warn"; return; }
      if (rev === 0) { badge.textContent = "healthy wheel"; badge.className = "verdict ok"; }
      else if (rev <= 2) { badge.textContent = "some reverse jumps"; badge.className = "verdict warn"; }
      else { badge.textContent = "reverse jumps detected"; badge.className = "verdict fail"; }
    }
    wheelBox && wheelBox.addEventListener("wheel", function (e) {
      e.preventDefault();
      steps += 1;
      var d = Math.abs(e.deltaY);
      if (d > maxDelta) { maxDelta = d; }
      var nd = e.deltaY < 0 ? -1 : 1;
      var now = performance.now();
      if (nd === dir) { runLen += 1; }
      else {
        // A single step the other way within 300 ms after at least three
        // steps in one direction is treated as a reverse jump.
        if (runLen >= 3 && (now - lastDirT) < 300) { rev += 1; }
        dir = nd; runLen = 1; lastDirT = now;
      }
      if (e.deltaY < 0) { up += 1; } else { down += 1; }
      setText("r-steps", String(steps));
      setText("r-up", String(up));
      setText("r-down", String(down));
      setText("r-rev", String(rev));
      setText("r-delta", fmt(maxDelta, 0));
      wheelVerdict();
      flash("r-steps");
    }, { passive: false });
    $("btn-wheel") && $("btn-wheel").addEventListener("click", function () {
      steps = 0; up = 0; down = 0; maxDelta = 0; rev = 0; dir = 0; runLen = 0; lastDirT = 0;
      setText("r-steps", "0"); setText("r-up", "0"); setText("r-down", "0"); setText("r-rev", "0"); setText("r-delta", "0");
      var badge = $("wheel-verdict"); if (badge) { badge.textContent = "standby"; badge.className = "verdict warn"; }
      setText("wheel-hint", "Scroll up and down inside this box. The page stays still while you test.");
      if (wheelBox) { wheelBox.focus(); }
    });
  }

  /* ---------------- eDPI calculator ---------------- */
  if (kind === "edpi") {
    function calcEdpi() {
      var dpi = parseFloat(($("in-dpi") || {}).value);
      var sens = parseFloat(($("in-sens") || {}).value);
      if (dpi > 0 && sens > 0) {
        var edpi = dpi * sens;
        setText("r-edpi", fmt(edpi, 0));
        var cm = 2.54 * 1000 / edpi;
        setText("r-cm", fmt(cm, 2) + " cm");
      } else {
        setText("r-edpi", "--"); setText("r-cm", "--");
      }
    }
    ["in-dpi", "in-sens"].forEach(function (id) {
      $(id) && $(id).addEventListener("input", calcEdpi);
    });
    calcEdpi();
  }

  /* ---------------- Latency estimate ---------------- */
  if (kind === "latency") {
    var latSamples = [], latPending = false;
    var latBox = $("lat-box");
    function latVerdict(avg) {
      var badge = $("lat-verdict");
      if (!badge) { return; }
      if (latSamples.length === 0) { badge.textContent = "standby"; badge.className = "verdict warn"; return; }
      if (latSamples.length < 3) { badge.textContent = "warming up"; badge.className = "verdict warn"; return; }
      if (avg <= 16) { badge.textContent = "low latency"; badge.className = "verdict ok"; }
      else if (avg <= 33) { badge.textContent = "typical range"; badge.className = "verdict warn"; }
      else { badge.textContent = "high delay"; badge.className = "verdict fail"; }
    }
    latBox && latBox.addEventListener("pointerdown", function (e) {
      if (e.button !== 0) { return; }
      e.preventDefault();
      latPending = true;
      latBox.style.background = "var(--accent-wash)";
      requestAnimationFrame(function () {
        if (!latPending) { return; }
        latPending = false;
        latBox.style.background = "";
        var t = performance.now();
        requestAnimationFrame(function () {
          var delta = performance.now() - t;
          latSamples.push(delta);
          setText("r-lat", fmt(delta, 1) + " ms");
          setText("r-samples", String(latSamples.length));
          var best = Math.min.apply(null, latSamples);
          setText("r-best", fmt(best, 1) + " ms");
          if (latSamples.length > 1) {
            var avg = latSamples.reduce(function (a, b) { return a + b; }, 0) / latSamples.length;
            var spread = Math.max.apply(null, latSamples) - best;
            // setReadout keeps the unit as a real <small> so the big figure holds
            // its size while the unit drops to the muted caption style.
            setReadout("r-avg", fmt(avg, 1) + "<small> ms</small>");
            setText("r-spread", fmt(spread, 1) + " ms");
            latVerdict(avg);
          }
          flash("r-avg");
        });
      });
    });
    $("btn-lat") && $("btn-lat").addEventListener("click", function () {
      latSamples = [];
      setReadout("r-avg", "--"); setText("r-lat", "--"); setText("r-best", "--");
      setText("r-samples", "0"); setText("r-spread", "--");
      latVerdict(0);
    });
    latVerdict(0);
  }

  /* ---------------- Double click ---------------- */
  if (kind === "double") {
    var lastClick = 0, gaps = [], doubleCount = 0;
    var dcBox = $("dc-box");
    dcBox && dcBox.addEventListener("pointerdown", function (e) {
      if (e.button !== 0) { return; }
      e.preventDefault();
      var now = performance.now();
      if (lastClick > 0) {
        var gap = now - lastClick;
        gaps.push(gap);
        if (gap < 150) { doubleCount += 1; }
        setText("r-gap", fmt(gap, 0) + " ms");
        setText("r-fast", String(doubleCount));
        var badge = $("dc-verdict");
        if (badge) {
          if (gap < 80) { badge.textContent = "very short gap"; badge.className = "verdict fail"; }
          else if (gap < 150) { badge.textContent = "short gap"; badge.className = "verdict warn"; }
          else { badge.textContent = "normal gap"; badge.className = "verdict ok"; }
        }
        flash("r-gap");
      }
      lastClick = now;
      setText("r-total", String(gaps.length));
    });
    dcBox && dcBox.addEventListener("contextmenu", function (e) { e.preventDefault(); });
    $("btn-dc") && $("btn-dc").addEventListener("click", function () {
      lastClick = 0; gaps = []; doubleCount = 0;
      setText("r-gap", "--"); setText("r-fast", "0"); setText("r-total", "0");
      var badge = $("dc-verdict"); if (badge) { badge.textContent = "ready"; badge.className = "verdict ok"; }
    });
  }

  /* ---------------- CPM / right click CPS ----------------
     Both tools run a five second round. The CPM tool counts left button
     presses only and reports clicks per minute (rate per second times 60).
     The right click tool reports raw clicks per second. */
  function makeCps(kindName, buttonFilter, perMinute) {
    var count = 0, start = 0, running = false, ticker = null;
    var box = $(kindName + "-box");
    var seconds = 5;
    function finish() {
      running = false;
      clearInterval(ticker);
      var secs = (performance.now() - start) / 1000;
      var rate = count / secs;
      setText(kindName + "-cps", fmt(perMinute ? rate * 60 : rate, 2));
      setText(kindName + "-total", String(count));
      setText(kindName + "-span", fmt(secs, 1) + " s");
      setText(kindName + "-hint", "Round complete. Click again to run another one.");
    }
    box && box.addEventListener("pointerdown", function (e) {
      if (buttonFilter !== null && e.button !== buttonFilter) { return; }
      e.preventDefault();
      if (!running) {
        running = true; count = 1; start = performance.now();
        setText(kindName + "-total", "1");
        setText(kindName + "-cps", "--");
        setText(kindName + "-span", "0.0 s");
        setText(kindName + "-hint", "Go for " + seconds + " seconds.");
        clearInterval(ticker);
        ticker = setInterval(function () {
          var elapsed = performance.now() - start;
          setText(kindName + "-span", fmt(elapsed / 1000, 1) + " s");
          if (elapsed >= seconds * 1000) { finish(); }
        }, 100);
        return;
      }
      count += 1;
      setText(kindName + "-total", String(count));
    });
    box && box.addEventListener("contextmenu", function (e) { e.preventDefault(); });
  }
  if (kind === "cpm") { makeCps("cpm", 0, true); }
  if (kind === "right") { makeCps("right", 2, false); }

  /* ---------------- Accuracy test ---------------- */
  if (kind === "accuracy") {
    var hits = 0, shots = 0, scoreTotal = 0, target = null;
    var accBox = $("acc-box");
    function newTarget() {
      if (!accBox) { return; }
      if (target) { target.remove(); }
      target = document.createElement("div");
      target.className = "acc-target";
      var w = accBox.clientWidth, h = accBox.clientHeight;
      target.style.left = (30 + Math.random() * Math.max(20, w - 100)) + "px";
      target.style.top = (30 + Math.random() * Math.max(20, h - 100)) + "px";
      accBox.appendChild(target);
    }
    accBox && accBox.addEventListener("pointerdown", function (e) {
      if (!target) { return; }
      var r = target.getBoundingClientRect();
      var cx = r.left + r.width / 2, cy = r.top + r.height / 2;
      var dist = Math.sqrt(Math.pow(e.clientX - cx, 2) + Math.pow(e.clientY - cy, 2));
      var score = Math.max(0, 100 - dist * 2);
      shots += 1; scoreTotal += score;
      if (dist <= r.width / 2) { hits += 1; }
      setText("r-shots", String(shots));
      setText("r-hits", String(hits));
      setText("r-score", fmt(scoreTotal / shots, 1));
      flash("r-score");
      newTarget();
    });
    $("btn-acc") && $("btn-acc").addEventListener("click", function () {
      hits = 0; shots = 0; scoreTotal = 0;
      setText("r-shots", "0"); setText("r-hits", "0"); setText("r-score", "--");
      newTarget();
    });
    newTarget();
  }

  /* ---------------- PSA method calculator ---------------- */
  if (kind === "psa") {
    function calcPsa() {
      var dpi = parseFloat(($("psa-dpi") || {}).value);
      var sens = parseFloat(($("psa-sens") || {}).value);
      var out = $("psa-out");
      if (!out) { return; }
      if (!(dpi > 0 && sens > 0)) { out.innerHTML = ""; return; }
      var edpi = dpi * sens;
      var rows = [0.5, 0.75, 1, 1.25, 1.5, 2].map(function (mult) {
        var target = edpi * mult;
        return "<tr><td>" + mult.toFixed(2) + "x</td><td>" + fmt(target, 0) + "</td><td>" + fmt(target / dpi, 3) + "</td><td>" + fmt(2.54 * 1000 / target, 2) + " cm</td></tr>";
      }).join("");
      out.innerHTML = "<table><thead><tr><th>Step</th><th>eDPI</th><th>In game sens</th><th>CM per 360</th></tr></thead><tbody>" + rows + "</tbody></table>";
    }
    ["psa-dpi", "psa-sens"].forEach(function (id) {
      $(id) && $(id).addEventListener("input", calcPsa);
    });
    calcPsa();
  }
})();
