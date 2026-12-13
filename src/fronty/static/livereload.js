// Dev only. The event stream drops when the server restarts; poll until it is back, then reload.
(() => {
  const events = new EventSource('/_fx/reload');
  events.onerror = () => {
    events.close();
    setInterval(() => fetch('/', { method: 'HEAD' }).then(() => location.reload(), () => {}), 400);
  };
})();
