// Dev only. The stream drops when the dev server restarts; reconnect, and reload once it is back.
// Backoff (0.5s, growing to 10s) keeps a stopped server from flooding the network.
(() => {
  let delay = 500;
  let dropped = false;
  (function connect() {
    const events = new EventSource('/_fx/reload');
    events.onopen = () => {
      if (dropped) location.reload();
      delay = 500;
    };
    events.onerror = () => {
      events.close();
      dropped = true;
      setTimeout(connect, delay);
      delay = Math.min(delay * 1.5, 10000);
    };
  })();
})();
