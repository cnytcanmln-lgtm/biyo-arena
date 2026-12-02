// Biyo-Arena Anonim Süre ve Bölüm Takip Modülü
// Saha uygulamasına başlarken Google Apps Script Web App URL'sini aşağıya yapıştırın:
window.BIYO_LOG_URL = "";

(function () {
  function getSession() {
    try {
      const mode = localStorage.getItem("biyo_mode") || "guest";
      const code = localStorage.getItem("biyo_code") || "";
      return { mode, code };
    } catch (e) { return { mode: "guest", code: "" }; }
  }

  const sess = getSession();
  if (sess.mode !== "research" || !sess.code || !window.BIYO_LOG_URL) return;

  const page = location.pathname.split("/").pop() || "index.html";
  const startMs = Date.now();

  function sendLog(eventName) {
    const sec = Math.round((Date.now() - startMs) / 1000);
    const payload = JSON.stringify({
      code: sess.code,
      page: page,
      event: eventName,
      seconds: sec,
      ts: new Date().toISOString()
    });
    try {
      if (navigator.sendBeacon) {
        navigator.sendBeacon(window.BIYO_LOG_URL, payload);
      } else {
        fetch(window.BIYO_LOG_URL, { method: "POST", mode: "no-cors", body: payload, keepalive: true });
      }
    } catch (e) {}
  }

  sendLog("start");
  setInterval(() => sendLog("heartbeat"), 60000);
  window.addEventListener("pagehide", () => sendLog("exit"));
})();
