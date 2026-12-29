(function () {
  "use strict";

  const chapters = [
    "evrim_arenasi_senaryo1.html",
    "biyo_arena_senaryo2_bolum1.html",
    "biyo_arena_senaryo2_bolum2.html",
    "biyo_arena_senaryo2_bolum3.html",
    "biyo_arena_senaryo3.html"
  ];
  const badges = [
    { id: "micro-evolution", name: "Mikro-Evrim Kâşifi" },
    { id: "kepler-geneticist", name: "Kepler-9 Genetikçisi" },
    { id: "mutation-detective", name: "Mutasyon Dedektifi" },
    { id: "dna-codebreaker", name: "DNA Şifre Çözücü" },
    { id: "biotech-lead-researcher", name: "Biyoteknoloji Baş Araştırmacısı" }
  ];
  const page = location.pathname.split("/").pop() || "";
  const chapterIndex = chapters.indexOf(page);
  if (chapterIndex < 0) return;

  const codePattern = /^OGR-(?:0[1-9]|[1-4]\d|50)$/;
  const code = (() => {
    try { return (sessionStorage.getItem("biyo_code") || "").toUpperCase(); }
    catch (e) { return ""; }
  })();
  const isTestCode = code === "TEST-01";
  const redirectToPortal = () => {
    document.documentElement.style.display = "none";
    location.replace("index.html");
  };

  if (!codePattern.test(code) && !isTestCode) {
    redirectToPortal();
    return;
  }

  const storageKey = `biyo_ilerleme_${code}`;
  let progress;
  try {
    if (sessionStorage.getItem("biyo_mode") !== (isTestCode ? "test" : "research")) {
      redirectToPortal();
      return;
    }
    if (!isTestCode && !/^\d{3,4}$/.test(localStorage.getItem("biyo_okul_no_" + code) || "")) {
      redirectToPortal();
      return;
    }
    const saved = isTestCode ? null : JSON.parse(localStorage.getItem(storageKey) || "null");
    const unlocked = isTestCode ? chapters.length - 1 : Number.isInteger(saved && saved.unlocked) ? Math.max(0, Math.min(chapters.length - 1, saved.unlocked)) : 0;
    const completed = Array.isArray(saved && saved.completed)
      ? [...new Set(saved.completed.filter(index => Number.isInteger(index) && index >= 0 && index < chapters.length))]
      : [];
    const storedBadges = Array.isArray(saved && saved.badges)
      ? saved.badges.filter(id => badges.some(badge => badge.id === id))
      : completed.map(index => badges[index].id);
    progress = { unlocked, current: 0, completed, badges: [...new Set(storedBadges)], started: Boolean(saved && saved.started) };
    if (!isTestCode && chapterIndex > unlocked) {
      redirectToPortal();
      return;
    }
    progress.current = chapterIndex;
    progress.started = true;
    if (!isTestCode) localStorage.setItem(storageKey, JSON.stringify(progress));
  } catch (e) {
    redirectToPortal();
    return;
  }

  function save() {
    if (isTestCode) return;
    try { localStorage.setItem(storageKey, JSON.stringify(progress)); } catch (e) {}
  }

  window.BiyoProgress = {
    complete() {
      const firstCompletion = !progress.completed.includes(chapterIndex);
      const badge = badges[chapterIndex];
      if (firstCompletion) {
        progress.completed.push(chapterIndex);
        if (!progress.badges.includes(badge.id)) progress.badges.push(badge.id);
      }
      const nextIndex = Math.min(chapterIndex + 1, chapters.length - 1);
      progress.unlocked = Math.max(progress.unlocked, nextIndex);
      progress.current = nextIndex;
      progress.started = chapterIndex < chapters.length - 1;
      save();
      if (!isTestCode && firstCompletion && typeof window.biyoLog === "function") {
        window.biyoLog("bolum_tamamlandi", "rozet:" + badge.name);
      }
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