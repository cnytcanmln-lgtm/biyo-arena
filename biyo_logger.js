// Biyo-Arena Anonim Süre ve Bölüm Takip Modülü
// Canlı Google Apps Script Web App uç noktası:
window.BIYO_LOG_URL = "https://script.google.com/macros/s/AKfycbwvp6gm1x_p4WXDzhZhNT13NyuC1a_r3i_b2xnqKSpWulsSLPvf8lTTJHLpKhFdjjqKYA/exec";

(function () {
  function getSession() {
    try {
      const mode = sessionStorage.getItem("biyo_mode") || "";
      const code = sessionStorage.getItem("biyo_code") || "";
      return { mode, code };
    } catch (e) { return { mode: "", code: "" }; }
  }

  const sess = getSession();
  const logUrl = typeof window.BIYO_LOG_URL === "string" ? window.BIYO_LOG_URL.trim() : "";
  if (sess.mode !== "research" || !/^OGR-(?:0[1-9]|[1-4]\d|50)$/.test(sess.code) || !logUrl) return;

  const page = location.pathname.split("/").pop() || "index.html";
  const startMs = Date.now();
  let activeMs = 0;
  let activeSince = document.visibilityState === "visible" ? performance.now() : null;

  function accrueActiveTime() {
    if (activeSince !== null) {
      activeMs += Math.max(0, performance.now() - activeSince);
      activeSince = null;
    }
  }

  function activeSeconds() {
    const currentActiveMs = activeMs + (activeSince !== null && document.visibilityState === "visible" ? Math.max(0, performance.now() - activeSince) : 0);
    return Math.floor(currentActiveMs / 1000);
  }

  function deviceType() {
    const ua = navigator.userAgent || "";
    const width = (window.screen && window.screen.width) || window.innerWidth;
    const isTablet = /ipad|tablet|playbook|silk/i.test(ua) || (/android/i.test(ua) && !/mobile/i.test(ua)) || (navigator.maxTouchPoints > 1 && width >= 600 && width <= 1366);
    if (isTablet) return "Tablet";
    if (/iphone|ipod|mobile|android/i.test(ua) || width < 600) return "Telefon";
    return "Bilgisayar";
  }

  function screenSize() {
    const width = (window.screen && window.screen.width) || window.innerWidth;
    const height = (window.screen && window.screen.height) || window.innerHeight;
    return `${width}x${height}`;
  }

  function sendLog(eventName) {
    const sec = Math.round((Date.now() - startMs) / 1000);
    const payload = JSON.stringify({
      code: sess.code,
      page: page,
      event: eventName,
      seconds: sec,
      cihaz_turu: deviceType(),
      ekran: screenSize(),
      aktif_sure_sn: activeSeconds(),
      ts: new Date().toISOString()
    });
    try {
      if (navigator.sendBeacon) {
        navigator.sendBeacon(logUrl, new Blob([payload], { type: "application/json" }));
      } else {
        fetch(logUrl, { method: "POST", mode: "no-cors", body: payload, keepalive: true });
      }
    } catch (e) {}
  }

  document.addEventListener("visibilitychange", () => {
    if (document.visibilityState === "visible") {
      if (activeSince === null) activeSince = performance.now();
    } else accrueActiveTime();
  });

  sendLog("start");
  setInterval(() => sendLog("aktif_sure_nabiz"), 30000);
  window.addEventListener("pagehide", () => {
    accrueActiveTime();
    sendLog("exit");
  });
})();
