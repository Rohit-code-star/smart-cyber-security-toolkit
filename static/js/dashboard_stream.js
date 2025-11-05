// static/js/dashboard_stream.js
(function () {
  // Read JSON logs embedded in the page
  const dataEl = document.getElementById('logs-data');
  if (!dataEl) return;

  let logs;
  try {
    logs = JSON.parse(dataEl.textContent || '[]');
  } catch (e) {
    console.error("Invalid logs JSON", e);
    logs = [];
  }

  const streamWindow = document.querySelector('.terminal-stream .stream-window');
  if (!streamWindow) return;

  // Helper: format timestamp + message
  function formatLine(log) {
    // Example display: [2025-11-05 00:12:34] $ Phishing Scan → ⚠ HIGH RISK
    const ts = log.timestamp || '';
    const type = log.scan_type || 'Scan';
    const res = log.result || '';
    return `[${ts}] $ ${type} → ${res}`;
  }

  // Classify line type for color
  function lineClass(log) {
    const txt = (log.result || '').toLowerCase();
    if (txt.includes('phish') || txt.includes('fake') || txt.includes('spam') || txt.includes('high')) return 'danger';
    if (txt.includes('susp') || txt.includes('warn') || txt.includes('likely')) return 'warn';
    return 'safe';
  }

  // Push a single stream line (animated)
  function pushLine(text, cls) {
    // mark old lines to fade
    const existing = streamWindow.querySelectorAll('.stream-line');
    if (existing.length > 25) {
      // older lines become faded
      existing[0].classList.add('old');
      // optionally remove excess after large length
      if (existing.length > 60) existing[0].remove();
    }

    const el = document.createElement('div');
    el.className = `stream-line ${cls}`;
    el.textContent = text;
    streamWindow.appendChild(el);

    // allow layout then animate
    requestAnimationFrame(() => {
      el.classList.add('show');
      // auto-scroll to bottom smoothly
      streamWindow.scrollTo({ top: streamWindow.scrollHeight, behavior: 'smooth' });
    });
  }

  // Stream logs sequentially with variable delay for natural feel
  (async function streamLogs() {
    for (let i = logs.length - 1; i >= 0; i--) {
      const log = logs[i];
      const text = formatLine(log);
      const cls = lineClass(log);
      pushLine(text, cls);

      // variable delay: newer entries show slightly faster
      const base = 220; // base ms
      const variance = Math.min(600, 50 + (logs.length - i) * 8);
      await new Promise(r => setTimeout(r, base + Math.floor(Math.random() * variance)));
    }
  })();

  // Optional: live append when page posts new result (forms redirect back)
  // If you want real-time without page reload, later we can add websockets.
})();
