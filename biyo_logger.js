(function () {
  var LOG_URL = window.BIYO_LOG_URL || "https://script.google.com/macros/s/AKfycbwvp6gm1x_p4WXDzhZhNT13NyuC1a_r3i_b2xnqKSpWulsSLPvf8lTTJHLpKhFdjjqKYA/exec";
  window.BIYO_LOG_URL = LOG_URL;

  var CODE_RE = /^OGR-(?:0[1-9]|[1-4]\d|50)$/;
  var startTs = Date.now();
  var activeSec = 0;
  var lastSentActive = -1;

  function isTestCode() {
    try {
      var c = (sessionStorage.getItem("biyo_code") || "").trim().toUpperCase();
      return /^TEST-/.test(c);
    } catch (e) {
      return false;
    }
  }

  function getCode() {
    try {
      var c = (sessionStorage.getItem("biyo_code") || "").trim().toUpperCase();
      return CODE_RE.test(c) ? c : "";
    } catch (e) {
      return "";
    }
  }

  function getDevice() {
    var ua = navigator.userAgent || "";
    var w = Math.min(window.screen.width || 0, window.screen.height || 0);
    if (/iPad|Tablet|PlayBook|Silk/i.test(ua) || (/Android/i.test(ua) && !/Mobile/i.test(ua))) return "Tablet";
    if (/Mobi|Android|iPhone|iPod/i.test(ua) || (w > 0 && w < 640)) return "Telefon";
    return "Bilgisayar";
  }

  function getScreen() {
    return (window.screen.width || window.innerWidth || 0) + "x" + (window.screen.height || window.innerHeight || 0);
  }

  function getPage() {
    var p = (location.pathname || "").split("/").pop();
    return p || "index.html";
  }

  function getSavedProgress(code) {
    try {
      var raw = localStorage.getItem("biyo_ilerleme_" + code);
      if (!raw) return "";
      var p = JSON.parse(raw);
      var comp = Array.isArray(p.completed) ? p.completed.join("-") : "";
      return "acik:" + (p.unlocked || 0) + ",biten:" + comp;
    } catch (e) {
      return "";
    }
  }

  function getSchoolNumber(code) {
    try {
      var value = localStorage.getItem("biyo_okul_no_" + code) || "";
      return /^\d{3,4}$/.test(value) ? value : "";
    } catch (e) {
      return "";
    }
  }

  function buildPayload(eventName, extra) {
    var code = getCode();
    if (!code || !LOG_URL) return null;
    var totalSec = Math.max(0, Math.round((Date.now() - startTs) / 1000));
    var detail = extra !== undefined && extra !== null ? String(extra) : "";
    if (eventName === "sayfa_acildi" || eventName === "bolum_tamamlandi") {
      var schoolNo = getSchoolNumber(code);
      if (schoolNo) detail = [detail, "okul_no:" + schoolNo].filter(Boolean).join(" | ");
    }
    return {
      code: code,
      page: getPage(),
      event: eventName || "olay",
      seconds: totalSec,
      aktif_sure_sn: activeSec,
      cihaz_turu: getDevice(),
      ekran: getScreen(),
      detay: detail,
      ts: new Date().toISOString()
    };
  }

  function send(eventName, extra, useBeacon) {
    if (isTestCode()) return;
    var payload = buildPayload(eventName, extra);
    if (!payload) return;
    var body = JSON.stringify(payload);
    try {
      if (useBeacon && navigator.sendBeacon) {
        var blob = new Blob([body], { type: "text/plain;charset=utf-8" });
        if (navigator.sendBeacon(LOG_URL, blob)) return;
      }
      fetch(LOG_URL, {
        method: "POST",
        mode: "no-cors",
        keepalive: true,
        headers: { "Content-Type": "text/plain;charset=utf-8" },
        body: body
      }).catch(function () {});
    } catch (e) {}
  }

  setInterval(function () {
    if (document.visibilityState === "visible" && getCode()) {
      activeSec += 1;
    }
  }, 1000);

  setInterval(function () {
    if (activeSec > 0 && activeSec !== lastSentActive) {
      lastSentActive = activeSec;
      send("aktif_sure_nabiz", "", false);
    }
  }, 30000);

  document.addEventListener("visibilitychange", function () {
    if (document.visibilityState === "hidden" && activeSec !== lastSentActive) {
      lastSentActive = activeSec;
      send("oturum_gizlendi", "", true);
    }
  });

  window.addEventListener("pagehide", function () {
    send("oturum_kapanis", "", true);
  });

  var initCode = getCode();
  if (initCode) {
    send("sayfa_acildi", getSavedProgress(initCode), false);
  }

  window.biyoLog = function (eventName, extra) { send(eventName, extra, false); };
  window.BiyoLogger = { log: window.biyoLog, send: send };
})();