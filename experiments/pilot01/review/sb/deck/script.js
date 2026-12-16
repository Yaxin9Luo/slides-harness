(function () {
  "use strict";

  var STAGE_W = 1920;
  var STAGE_H = 1080;
  var viewport = document.getElementById("viewport");
  var stage = document.getElementById("stage");
  var slides = Array.prototype.slice.call(document.querySelectorAll(".slide"));
  var total = slides.length;
  var current = 0;

  /* ---------- Scale the fixed 1920x1080 stage to fit the viewport ---------- */
  function rescale() {
    var scale = Math.min(window.innerWidth / STAGE_W, window.innerHeight / STAGE_H);
    stage.style.setProperty("--stage-scale", scale);
  }
  window.addEventListener("resize", rescale);
  rescale();

  /* ---------- Slide transitions ---------- */
  var navDots = Array.prototype.slice.call(document.querySelectorAll(".nav-dot"));
  var navCount = document.getElementById("navCount");

  function render() {
    slides.forEach(function (slide, i) {
      if (i === current) slide.setAttribute("data-state", "active");
      else if (i < current) slide.setAttribute("data-state", "prev");
      else slide.setAttribute("data-state", "next");
    });
    navDots.forEach(function (dot, i) {
      dot.classList.toggle("active-dot", i === current);
    });
    navCount.textContent = (current + 1) + " / " + total;
  }

  function goTo(index) {
    if (index < 0) index = 0;
    if (index > total - 1) index = total - 1;
    current = index;
    render();
  }

  function next() { goTo(current + 1); }
  function prev() { goTo(current - 1); }

  document.getElementById("nextBtn").addEventListener("click", next);
  document.getElementById("prevBtn").addEventListener("click", prev);
  navDots.forEach(function (dot) {
    dot.addEventListener("click", function () {
      goTo(parseInt(dot.getAttribute("data-goto"), 10));
    });
  });

  window.addEventListener("keydown", function (e) {
    switch (e.key) {
      case "ArrowRight":
      case "PageDown":
      case " ":
      case "Spacebar":
        e.preventDefault();
        next();
        break;
      case "ArrowLeft":
      case "PageUp":
        e.preventDefault();
        prev();
        break;
      case "Home":
        e.preventDefault();
        goTo(0);
        break;
      case "End":
        e.preventDefault();
        goTo(total - 1);
        break;
    }
  });

  render();

  /* ---------- Interactive comparison (slide 3) ---------- */
  var PAVED = 80;
  var GARDEN = 50;
  var slider = document.getElementById("pctSlider");
  var pctValue = document.getElementById("pctValue");
  var runoffValue = document.getElementById("runoffValue");
  var reductionValue = document.getElementById("reductionValue");
  var liveWater = document.getElementById("liveWater");
  var presetBtns = Array.prototype.slice.call(document.querySelectorAll(".preset-btn"));

  function updateComparison() {
    var pct = parseInt(slider.value, 10);
    var runoff = PAVED - (PAVED - GARDEN) * (pct / 100);
    var reduction = PAVED - runoff;
    var reductionPct = (reduction / PAVED) * 100;

    pctValue.textContent = pct + "%";
    runoffValue.textContent = runoff.toFixed(1) + " m³";
    reductionValue.textContent = reduction.toFixed(1) + " m³ (" + Math.round(reductionPct) + "%)";
    liveWater.style.height = (runoff / PAVED) * 100 + "%";

    presetBtns.forEach(function (btn) {
      var btnPct = parseInt(btn.getAttribute("data-pct"), 10);
      btn.classList.toggle("active-preset", btnPct === pct);
    });
  }

  slider.addEventListener("input", updateComparison);

  presetBtns.forEach(function (btn) {
    btn.addEventListener("click", function () {
      slider.value = btn.getAttribute("data-pct");
      updateComparison();
    });
  });

  updateComparison();
})();
