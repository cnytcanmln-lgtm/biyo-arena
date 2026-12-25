(function () {
  "use strict";

  const chapters = [
    "evrim_arenasi_senaryo1.html",
    "biyo_arena_senaryo2_bolum1.html",
    "biyo_arena_senaryo2_bolum2.html",
    "biyo_arena_senaryo2_bolum3.html",
    "biyo_arena_senaryo3.html"
  ];
  const page = location.pathname.split("/").pop() || "";
  const chapterIndex = chapters.indexOf(page);
  if (chapterIndex < 0) return;

  const codePattern = /^OGR-(?:0[1-9]|[1-4]\d|50)$/;
  const code = (() => {
    try { return (sessionStorage.getItem("biyo_code") || "").toUpperCase(); }
    catch (e) { return ""; }
  })();
  const redirectToPortal = () => {
    document.documentElement.style.display = "none";
    location.replace("index.html");
  };

  if (!codePattern.test(code)) {
    redirectToPortal();
    return;
  }

  const storageKey = `biyo_ilerleme_${code}`;
  let progress;
  try {
    if (sessionStorage.getItem("biyo_mode") !== "research") {
      redirectToPortal();
      return;
    }
    const saved = JSON.parse(localStorage.getItem(storageKey) || "null");
    const unlocked = Number.isInteger(saved && saved.unlocked) ? Math.max(0, Math.min(chapters.length - 1, saved.unlocked)) : 0;
    const completed = Array.isArray(saved && saved.completed)
      ? [...new Set(saved.completed.filter(index => Number.isInteger(index) && index >= 0 && index < chapters.length))]
      : [];
    progress = { unlocked, current: 0, completed, started: Boolean(saved && saved.started) };
    if (chapterIndex > unlocked) {
      redirectToPortal();
      return;
    }
    progress.current = chapterIndex;
    progress.started = true;
    localStorage.setItem(storageKey, JSON.stringify(progress));
  } catch (e) {
    redirectToPortal();
    return;
  }

  function save() {
    try { localStorage.setItem(storageKey, JSON.stringify(progress)); } catch (e) {}
  }

  window.BiyoProgress = {
    complete() {
      if (!progress.completed.includes(chapterIndex)) progress.completed.push(chapterIndex);
      const nextIndex = Math.min(chapterIndex + 1, chapters.length - 1);
      progress.unlocked = Math.max(progress.unlocked, nextIndex);
      progress.current = nextIndex;
      progress.started = chapterIndex < chapters.length - 1;
      save();
    }
  };

  document.addEventListener("DOMContentLoaded", () => {
    const resetButton = document.getElementById("btn-reset-chapter");
    if (!resetButton) return;
    resetButton.addEventListener("click", () => {
      if (window.confirm("Bu bölümü baştan başlatmak istiyor musun? Açılmış bölüm kilitlerin korunacak.")) {
        location.reload();
      }
    });
  });
})();