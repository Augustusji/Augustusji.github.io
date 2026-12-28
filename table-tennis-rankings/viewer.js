(() => {
  const dialog = document.querySelector("dialog");
  if (!dialog?.showModal) return;
  const byId = id => document.getElementById(id);
  const frame = dialog.querySelector(".viewport");
  const image = frame.querySelector("img");
  let scale, minimum, width, height, opener;
  function zoom(next, reset = false) {
    const {clientWidth: w, clientHeight: h} = frame;
    const cx = reset ? .5 : (frame.scrollLeft + w / 2) / frame.scrollWidth;
    const cy = reset ? .5 : (frame.scrollTop + h / 2) / frame.scrollHeight;
    minimum = Math.min(w / width, h / height, 1);
    scale = Math.min(4, Math.max(minimum, next));
    image.style.width = Math.floor(width * scale) + "px";
    frame.scrollLeft = frame.scrollWidth * cx - w / 2;
    frame.scrollTop = frame.scrollHeight * cy - h / 2;
    byId("level").textContent = Math.round(scale * 100) + "%";
    byId("out").disabled = scale <= minimum;
    byId("in").disabled = scale >= 4;
  }
  document.querySelectorAll("figure .enlarge").forEach(link => {
    link.addEventListener("click", e => {
      if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey || e.button) return;
      e.preventDefault();
      opener = link;
      const figure = link.closest("figure");
      const original = figure.querySelector("img");
      width = Number(original.getAttribute("width"));
      height = Number(original.getAttribute("height"));
      image.alt = original.alt;
      image.src = link.href;
      byId("viewer-title").textContent = figure.querySelector("strong").textContent;
      byId("description").textContent = [...figure.querySelectorAll("p")].map(p=>p.textContent).join(" ");
      byId("save").href = link.href;
      byId("save").textContent = link.href.endsWith(".svg") ? "Download SVG" : "Download PNG";
      byId("description").scrollTop = 0;
      dialog.showModal();
      zoom(0, true);
    });
  });
  byId("actual").onclick = () => zoom(1);
  byId("fit").onclick = () => zoom(0, true);
  byId("out").onclick = () => zoom(scale / 1.5);
  byId("in").onclick = () => zoom(scale * 1.5);
  window.addEventListener("resize", () => {
    if (dialog.open) zoom(scale === minimum ? 0 : scale);
  });
  dialog.addEventListener("close", () => {
    image.removeAttribute("src");
    opener.focus({preventScroll:true});
  });
})();
