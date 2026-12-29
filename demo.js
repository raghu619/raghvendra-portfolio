// Home page: one product, two shelves. Before the fix it lands with building supplies, after it with the drinks.
(function () {
  var demo = document.querySelector("[data-demo]");
  if (!demo) return;
  var say = demo.querySelector("[data-demo-say]");
  var buttons = Array.prototype.slice.call(demo.querySelectorAll("[data-demo-to]"));
  var text = {
    before: "The label was in German, and my AI put buttermilk with the building supplies.",
    after: say.textContent
  };
  var calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches, touched = false;

  function show(state, move) {
    demo.classList.toggle("is-moving", move);
    demo.setAttribute("data-state", state);
    say.textContent = text[state];
    buttons.forEach(function (b) { b.setAttribute("aria-pressed", String(b.getAttribute("data-demo-to") === state)); });
  }
  buttons.forEach(function (b) {
    b.addEventListener("click", function () {
      touched = true;
      var to = b.getAttribute("data-demo-to");
      if (to !== demo.getAttribute("data-state")) show(to, !calm);
    });
  });

  // Start with the mistake, then show the fix once, after there has been time to read.
  if (calm || !("IntersectionObserver" in window)) return;
  show("before", false);
  var seen = new IntersectionObserver(function (e) {
    if (!e[0].isIntersecting) return;
    seen.disconnect();
    setTimeout(function () { if (!touched) show("after", true); }, 4500);
  }, { threshold: 0.6 });
  seen.observe(demo.querySelector("svg"));
})();
