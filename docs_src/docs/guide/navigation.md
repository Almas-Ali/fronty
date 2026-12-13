# SPA navigation

Fronty sites behave like single-page apps with no extra code:

- Clicking a same-site link fetches the next page and swaps it in, without a full reload.
- Links are **prefetched on hover**, so navigation feels instant.
- Back/Forward work, and scroll position is restored.
- The title and the active nav link update, and screen readers announce the new page.

Every page is still a real server-rendered URL, so search engines, deep links and visitors without
JavaScript keep working.

## When a full load happens

- Links to other sites, `target="_blank"`, `download` links, and Ctrl/Cmd/Shift-clicks.
- Responses that aren't HTML (files, JSON).
- Links with `data_reload=True`: `ui.a('Logout', href='/logout', data_reload=True)`.

## Limits

Only the `<body>` and `<title>` are swapped. If a page adds its own `<head>` tags, they don't change during SPA navigation.
Inline `<script>` tags in the page body run again after each navigation.
