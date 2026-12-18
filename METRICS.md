# Metrics and privacy

The site uses no cookies, no advertising and no third-party trackers.

`metrics.js` exposes `window.msTrack(name, props)` and dispatches each event both as:

- a `CustomEvent('ms-metric', { detail: event })` on `window`;
- an entry in `window.__msMetrics` (useful for local inspection and tests);
- an optional HTTP POST/beacon when a collector is configured.

## Enabling a collector

The production endpoint is `https://mary-shelleys-world-metrics.vigliafg.workers.dev/collect`, served by the Cloudflare Worker in `cloudflare/metrics-worker/` and stored in the Analytics Engine dataset `mary_shelleys_world_metrics`.

`build_site.py` injects `window.MS_METRICS_ENDPOINT` before `metrics.js` (override with the `METRICS_ENDPOINT` environment variable). The endpoint receives `POST` requests with one JSON event object as `text/plain` body and returns `204`.

To redeploy the collector:

```bash
cd cloudflare/metrics-worker
npx wrangler deploy
```

Without an endpoint configured, events stay local and are not sent anywhere.

## Event names

| Event | When | Useful fields |
| --- | --- | --- |
| `page_view` | Every page load | `path`, `title`, `lang` |
| `text-first-click` | First click on a reading link (EPUB/TXT/PDF) | `work` or `essay` |
| `path-click` | Click on a reading-path link | `path` (path id) |
| `search_no_results` | Search/filter yields zero results | `query`, `fulltext` |
| `essay_cite` | Copy citation on an essay page | `slug`, `format` (`citation-plain`, `citation-bibtex`, `citation-ris`) |
| `fulltext_loaded` / `fulltext_error` | Full-text index loaded or failed | `texts` / `message` |
| `reader_cite` | Copy citation from the reader context | `work`, `edition` |

Each event also includes `path` and `ts` (client timestamp).

## Suggested report definitions

- **Time to first text click**: difference between `page_view` on home/start/work pages and the next `text-first-click` in the same session/session id.
- **Searches with no results**: count `search_no_results` grouped by normalized `query` and `fulltext`.
- **Most used reading paths**: count `path-click` grouped by `path`.
- **Most cited essay pages**: count `essay_cite` grouped by `slug` and `format`.

Recommended deployment: Cloudflare Pages + a small Worker writing aggregate counters to Cloudflare Analytics Engine or a KV/Logpush destination; keep raw IP addresses out of storage.
