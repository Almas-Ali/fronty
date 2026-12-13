// Fronty runtime: server actions + SPA navigation. Loaded once in <head>; listeners live on document,
// so they keep working when navigation swaps the <body>.

// Server actions: elements with data-fx call a Python @action and swap in the returned HTML.
(() => {
  async function run(el, form) {
    const body = new URLSearchParams(form ? new FormData(form) : undefined);
    if (el !== form && el.name) body.append(el.name, el.value);
    const target = el.dataset.fxSwap ? document.querySelector(el.dataset.fxSwap) : el;
    el.setAttribute('aria-busy', 'true');
    try {
      // The custom header blocks cross-site form posts (CSRF): browsers can't send it cross-origin without CORS.
      const res = await fetch('/_fx/action/' + encodeURIComponent(el.dataset.fx), {
        method: 'POST', headers: { 'X-Fronty': '1' }, body,
      });
      const html = await res.text();
      if (!res.ok) throw new Error(res.status + ' ' + html);
      if (html && target) target.outerHTML = html;
    } catch (err) {
      console.error('fronty action failed:', err);
    } finally {
      el.removeAttribute('aria-busy');
    }
  }
  document.addEventListener('click', (e) => {
    const el = e.target.closest('[data-fx]:not(form)');
    if (el) { e.preventDefault(); run(el, el.closest('form')); }
  });
  document.addEventListener('submit', (e) => {
    if (e.target.matches('form[data-fx]')) { e.preventDefault(); run(e.target, e.target); }
  });

  // SPA navigation: same-site links swap the page in place (no full reload), prefetched on hover.
  // Opt out per link with data-reload. Non-HTML responses (files, JSON) fall back to a normal load.
  const prefetched = new Map();
  const announcer = Object.assign(document.createElement('div'), { className: 'fx-sr-only' });
  announcer.setAttribute('aria-live', 'polite');
  let navId = 0;
  let current = location.pathname + location.search;

  const isInternal = (a) => a && a.href && a.origin === location.origin && !a.target
    && !a.hasAttribute('download') && !a.hasAttribute('data-reload') && !a.hasAttribute('data-fx');

  const fetchPage = (url) => fetch(url).then(async (res) => {
    const isHtml = (res.headers.get('content-type') || '').includes('text/html');
    return { isHtml, url: res.url, html: isHtml ? await res.text() : '' };
  });

  function prefetch(url) {
    const hit = prefetched.get(url);
    if (hit && Date.now() - hit.time < 10000) return;
    const page = fetchPage(url);
    page.catch(() => {});
    prefetched.set(url, { time: Date.now(), page });
  }

  async function navigate(url, push, scrollY = 0) {
    const id = ++navId;
    const hit = prefetched.get(url);
    prefetched.delete(url);  // use a prefetch once, so pages with changing data stay fresh
    let page;
    try {
      page = await (hit && Date.now() - hit.time < 10000 ? hit.page : fetchPage(url));
    } catch { page = null; }
    if (id !== navId) return;  // a newer click won
    if (!page || !page.isHtml) { location.href = url; return; }

    const doc = new DOMParser().parseFromString(page.html, 'text/html');
    const dest = new URL(page.url);
    dest.hash = new URL(url).hash;
    if (push) {
      history.replaceState({ scrollY: window.scrollY }, '');
      history.pushState({}, '', dest);
    }
    current = dest.pathname + dest.search;
    document.title = doc.title;
    document.body.replaceChildren(...doc.body.childNodes);
    // Scripts moved in from another document don't run; recreate the page's own ones so they do.
    document.body.querySelectorAll('script').forEach((old) => {
      const s = document.createElement('script');
      for (const a of old.attributes) s.setAttribute(a.name, a.value);
      s.textContent = old.textContent;
      old.replaceWith(s);
    });
    const anchor = dest.hash && document.getElementById(decodeURIComponent(dest.hash.slice(1)));
    if (anchor) anchor.scrollIntoView(); else window.scrollTo(0, scrollY);
    announcer.textContent = doc.title;  // screen readers hear the new page
    document.body.append(announcer);
  }

  document.addEventListener('click', (e) => {
    const a = e.target.closest('a');
    if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || !isInternal(a)) return;
    if (a.pathname + a.search === current && a.hash) return;  // same-page anchor: let the browser scroll
    e.preventDefault();
    navigate(a.href, true);
  });
  window.addEventListener('popstate', (e) => {
    if (location.pathname + location.search === current) return;  // only the #hash changed
    navigate(location.href, false, e.state?.scrollY || 0);
  });
  for (const type of ['mouseover', 'touchstart']) {
    document.addEventListener(type, (e) => {
      const a = e.target.closest && e.target.closest('a');
      if (isInternal(a) && a.pathname + a.search !== current) prefetch(a.href);
    }, { passive: true });
  }
})();
