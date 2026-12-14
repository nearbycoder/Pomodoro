(() => {
  const titles = [
    "Sunset Lookout", "Alpine Dawn", "Blue Hour", "Cherry Express", "Amalfi Coast", "Aurora Lodge",
    "Desert Caravan", "Kyoto Rain", "Saturn Rising", "Cape Light", "Maple Lake", "Neon Rooftops",
    "Tuscan Sun", "Blue Lagoon", "Jade River", "Lavender Drift", "Snowline", "Firefly Camp"
  ];
  const modes = { desk: "Window", menu: "Menu bar", mini: "Mini" };
  const get = selector => document.querySelector(selector);
  const stage = get(".stage");
  const tiles = get(".tiles");
  const hero = get("#hero-screen");
  const names = [...document.querySelectorAll(".modebar button")];
  const image = (prefix, i) => "./assets/scenes/" + prefix + "-" + String(i + 1).padStart(2, "0") + ".webp";
  let featured = 0;
  let current = 7;
  let mode = "menu";
  let bag = [];
  let lastChange = 0;

  function change(index, newMode, updateHero = true) {
    const nonce = ++lastChange;
    const preview = new Image();
    const sample = get("#sample");
    preview.onload = () => {
      if (lastChange !== nonce) return;
      sample.src = preview.src;
      sample.alt = modes[newMode] + " timer in " + titles[index];
      sample.width = preview.naturalWidth;
      sample.height = preview.naturalHeight;
      stage.dataset.mode = newMode;
      get("#wallpaper").src = image("print", index);
      stage.removeAttribute("aria-busy");
    };
    preview.onerror = () => {
      if (lastChange === nonce) stage.removeAttribute("aria-busy");
    };
    stage.setAttribute("aria-busy", "true");
    mode = newMode;
    current = index;
    preview.src = image(newMode, index);
    get("#current-name").textContent = titles[index];
    [...tiles.children].forEach((tile, i) => tile.setAttribute("aria-pressed", String(i === index)));
    names.forEach(button => button.setAttribute("aria-pressed", String(button.dataset.mode === mode)));
    if (updateHero) {
      featured = index;
      hero.src = image("desk", index);
      hero.alt = "Pomodora on " + titles[index] + " with a 25 minute focus timer";
      get("#hero-name").textContent = titles[index];
    }
  }

  titles.forEach((title, index) => {
    const tile = document.createElement("button");
    tile.title = title;
    tile.setAttribute("aria-label", title);
    tile.setAttribute("aria-pressed", String(current === index));
    const img = new Image(640, 640);
    img.loading = "lazy";
    img.src = image("print", index);
    img.alt = "";
    tile.append(img);
    tile.addEventListener("click", () => { bag = []; change(index, mode); });
    tiles.append(tile);
  });
  tiles.addEventListener("keydown", event => {
    const delta = {ArrowRight: 1, ArrowLeft: -1, ArrowUp: -6, ArrowDown: 6}[event.key];
    if (delta) {
      event.preventDefault();
      const from = [...tiles.children].indexOf(event.target);
      const to = (from + delta + titles.length) % titles.length;
      tiles.children[to].focus();
      tiles.children[to].click();
    }
  });
  names.forEach(button => button.addEventListener("click", () => change(current, button.dataset.mode, false)));
  get(".random").addEventListener("click", () => {
    if (!bag.length) {
      bag = titles.map((_, i) => i);
      for (let i = bag.length - 1; i > 0; --i) {
        const j = Math.floor(Math.random() * (i + 1));
        [bag[i], bag[j]] = [bag[j], bag[i]];
      }
      if (bag[bag.length - 1] === current) bag.unshift(bag.pop());
    }
    change(bag.pop(), mode);
  });
  document.querySelectorAll("[data-step]").forEach(button => button.addEventListener("click", () => {
    bag = [];
    change((featured + Number(button.dataset.step) + titles.length) % titles.length, mode);
  }));
  get(".switcher a").addEventListener("click", () => change(featured, mode, false));
})();
