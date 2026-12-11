const bar = document.querySelector(".cookie");
try {
  if (!localStorage.getItem("bm-cookie-notice")) bar.hidden = false;
} catch { bar.hidden = false; }
document.querySelector("#dismiss").addEventListener("click", () => {
  bar.hidden = true;
  try { localStorage.setItem("bm-cookie-notice", "seen"); } catch { /* Storage may be disabled. */ }
});
