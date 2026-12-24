// Makes the words of every [data-fit] as big as they can be: no wider than their box, and no higher than that part of the page.
addEventListener("load", async () => {
  await document.fonts.ready;
  for (const el of document.querySelectorAll("[data-fit]")) {
    const wide = innerWidth > innerHeight * 1.1;
    const most = innerHeight * (wide ? 0.62 : Number(el.dataset.fit) * (innerHeight > innerWidth * 1.6 ? 0.82 : 1));
    let [low, high] = [8, innerWidth];
    while (high - low > 0.5) {
      const size = (low + high) / 2;
      el.style.fontSize = `${size}px`;
      const range = document.createRange();
      range.selectNodeContents(el);
      const lines = Math.round(el.offsetHeight / (size * parseFloat(getComputedStyle(el).lineHeight) / size));
      const fits = range.getBoundingClientRect().width <= el.clientWidth + 1 && el.scrollWidth <= el.clientWidth + 1 && el.offsetHeight <= most && lines <= 4;
      fits ? (low = size) : (high = size);
    }
    el.style.fontSize = `${low}px`;
  }
});
