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
const hero = $(".hero"),
  scenes = all(".scene"),
  dots = all(".dots button");
if (scenes.length > 1) {
  let current = 0;
  function show(n) {
    const next = (n + scenes.length) % scenes.length;
    if (next === current) return;
    hero.style.setProperty("--incoming", n > current ? "25%" : "-25%");
    hero.dataset.theme = scenes[next].dataset.theme;
    scenes[current].hidden = true;
    dots[current].setAttribute("aria-pressed", "false");
    current = next;
    scenes[next].hidden = false;
    dots[next].setAttribute("aria-pressed", "true");
    const rail = dots[next].parentElement;
    if (rail.scrollWidth > rail.clientWidth) {
      rail.scrollLeft = dots[next].offsetLeft - rail.clientWidth / 2;
    }
  }
  dots.forEach((d, i) => (d.onclick = () => show(i)));
  $(".prev").onclick = () => show(current - 1);
  $(".forward").onclick = () => show(current + 1);
  hero.onkeydown = (e) => {
    if (e.key !== "ArrowLeft" && e.key !== "ArrowRight") return;
    e.preventDefault();
    const link = e.target.closest("a");
    show(current + (e.key === "ArrowLeft" ? -1 : 1));
    if (link)
      scenes[current]
        .querySelector("." + link.classList[0])
        .focus({ preventScroll: true });
    if (dots.includes(e.target)) dots[current].focus({ preventScroll: true });
  };
  let start,
    dragged = false;
  hero.onpointerdown = (e) => {
    dragged = false;
    if (!e.isPrimary || e.button !== 0 || e.target.closest("button")) return;
    start = e;
    e.target.setPointerCapture(e.pointerId);
  };
  hero.onpointercancel = () => {
    start = null;
  };
  hero.ondragstart = (e) => e.preventDefault();
  hero.onpointerup = (e) => {
    if (start?.pointerId !== e.pointerId) return;
    const dx = e.clientX - start.clientX,
      dy = e.clientY - start.clientY;
    start = null;
    if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy)) {
      dragged = true;
      show(current + Math.sign(dx));
    }
  };
  // A swipe can begin on a product link. Don't follow it after the slide changes.
  hero.addEventListener(
    "click",
    (e) => {
      if (dragged && e.detail) {
        e.preventDefault();
        e.stopPropagation();
        dragged = false;
      }
    },
    true,
  );
}
all(".peek").forEach(
  (b) => (b.onclick = () => b.nextElementSibling.showModal()),
);
all(".close").forEach((b) => (b.onclick = () => b.closest("dialog").close()));
const thumbs = all(".thumbs button");
if (thumbs.length) {
  const image = $(".detail .pack img");
  const stage = $(".delvor-stage");
  const colours = all(".wrapper-list button");
  let index = 0,
    turn = 0;
  function selectPhoto(target, direction = Math.sign(target - index)) {
    const next = (target + thumbs.length) % thumbs.length;
    if (next === index) return;
    index = next;
    const selected = thumbs[index],
      source = selected.querySelector("img");
    image.src = source.src;
    image.alt = source.alt;
    for (const button of [...thumbs, ...colours]) {
      button.setAttribute(
        "aria-pressed",
        button.dataset.photo === selected.dataset.photo,
      );
    }
    if (!stage) return;
    turn += direction * 60;
    stage.style.setProperty("--turn", turn + "deg");
    $(".gallery-status").textContent =
      image.alt + ", " + (index + 1) + " of " + thumbs.length;
    if (!matchMedia("(prefers-reduced-motion: reduce)").matches) {
      image.getAnimations().forEach((a) => a.cancel());
      image.animate(
        [
          {
            transform: `translateX(${direction * 28}%) rotate(${direction * 16}deg) scale(.72)`,
            opacity: 0,
          },
          {
            transform: `rotate(${direction * -4}deg) scale(1.04)`,
            opacity: 1,
            offset: 0.65,
          },
          { transform: "none", opacity: 1 },
        ],
        { duration: 520, easing: "ease-out" },
      );
    }
  }
  thumbs.forEach((button, i) => (button.onclick = () => selectPhoto(i)));
  colours.forEach((button) => {
    button.onclick = () => {
      selectPhoto(
        thumbs.findIndex((t) => t.dataset.photo === button.dataset.photo),
      );
      // On a phone the colour controls can be a full screen below the photo.
      stage.scrollIntoView({ block: "nearest" });
    };
  });
  if (stage) {
    $(".gallery-back").onclick = () => selectPhoto(index - 1);
    $(".gallery-next").onclick = () => selectPhoto(index + 1);
    $(".product-gallery").onkeydown = (e) => {
      if (e.key !== "ArrowLeft" && e.key !== "ArrowRight") return;
      e.preventDefault();
      selectPhoto(index + (e.key === "ArrowLeft" ? -1 : 1));
      if (thumbs.includes(e.target))
        thumbs[index].focus({ preventScroll: true });
    };
    let start;
    stage.onpointerdown = (e) => {
      if (!e.isPrimary || e.button !== 0 || e.target.closest("button")) return;
      stage.setPointerCapture(e.pointerId);
      start = e;
    };
    stage.onlostpointercapture = () => {
      start = null;
    };
    stage.onpointerup = (e) => {
      if (start?.pointerId !== e.pointerId) return;
      const dx = e.clientX - start.clientX,
        dy = e.clientY - start.clientY;
      start = null;
      if (Math.abs(dx) > 35 && Math.abs(dx) > Math.abs(dy))
        selectPhoto(index - Math.sign(dx));
    };
  }
}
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
