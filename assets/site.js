const $ = (s) => document.querySelector(s),
  all = (s) => [...document.querySelectorAll(s)];
const menu = $("#menu"),
  find = $("#find"),
  quick = $("#quick"),
  dropdown = $(".dropdown");
function closeNav() {
  dropdown.open = false;
  menu.setAttribute("aria-expanded", "false");
  find.setAttribute("aria-expanded", "false");
  quick.hidden = true;
}
document.addEventListener("click", (e) => {
  if (!e.target.closest("header")) closeNav();
});
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") closeNav();
});
menu.onclick = () => {
  const open = menu.getAttribute("aria-expanded") === "false";
  closeNav();
  menu.setAttribute("aria-expanded", open);
};
find.onclick = () => {
  const open = quick.hidden;
  closeNav();
  quick.hidden = !open;
  find.setAttribute("aria-expanded", open);
  if (open) quick.querySelector("input").focus();
};
const slides = all(".slide"),
  dots = all(".dots button");
if (slides.length > 1) {
  let current = 0;
  function show(n) {
    current = (n + slides.length) % slides.length;
    slides.forEach((s, i) => {
      s.hidden = i !== current;
      dots[i].setAttribute("aria-pressed", i === current);
    });
  }
  dots.forEach((d, i) => (d.onclick = () => show(i)));
  $(".prev").onclick = () => show(current - 1);
  $(".forward").onclick = () => show(current + 1);
  let x = 0;
  $(".art").addEventListener("touchstart", (e) => (x = e.touches[0].clientX), {
    passive: true,
  });
  $(".art").addEventListener("touchend", (e) => {
    const dx = x - e.changedTouches[0].clientX;
    if (Math.abs(dx) > 55) show(current - Math.sign(dx));
  });
}
all(".peek").forEach(
  (b) => (b.onclick = () => b.nextElementSibling.showModal()),
);
all(".close").forEach((b) => (b.onclick = () => b.closest("dialog").close()));
all(".thumbs button").forEach(
  (b) =>
    (b.onclick = () => {
      const image = $(".detail .pack img");
      image.src = b.firstElementChild.src;
      image.alt = b.firstElementChild.alt;
      all(".thumbs button").forEach((el) =>
        el.setAttribute("aria-pressed", el === b),
      );
    }),
);
all("form").forEach((form) =>
  form.addEventListener("submit", () => {
    const b = form.querySelector("button");
    b.disabled = true;
    b.textContent = "Please wait…";
  }),
);
window.addEventListener("pageshow", (e) => {
  if (e.persisted)
    all("form button:disabled").forEach((b) => {
      b.disabled = false;
      b.textContent = b.closest(".enquiry") ? "Send enquiry" : "Search";
    });
});
