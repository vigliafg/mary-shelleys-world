export default {
  async fetch(request, env) {
    const cors = {
      'Access-Control-Allow-Origin': '*',
      'Access-Control-Allow-Methods': 'POST, OPTIONS',
      'Access-Control-Allow-Headers': 'Content-Type',
    };
    if (request.method === 'OPTIONS') return new Response(null, { status: 204, headers: cors });
    if (request.method !== 'POST') return new Response('Method not allowed', { status: 405, headers: cors });
    const allowed = new Set([
      'page_view', 'text-first-click', 'path-click', 'search_no_results',
      'essay_cite', 'fulltext_loaded', 'fulltext_error', 'reader_cite',
    ]);
    try {
      const event = JSON.parse(await request.text());
      const name = String(event.name || '');
      if (!allowed.has(name)) return new Response('unknown event', { status: 400, headers: cors });
      const truncate = (value, max = 300) => String(value ?? '').slice(0, max);
      const blobs = [
        name,
        truncate(event.path, 500),
        truncate(event.work || event.essay || event.slug || event.pathId || ''),
        truncate(event.edition || event.format || ''),
        truncate(event.query, 300),
        truncate(event.lang, 8),
      ];
      await env.METRICS.writeDataPoint({
        blobs,
        doubles: [1],
        indexes: [name],
      });
      return new Response(null, { status: 204, headers: cors });
    } catch (error) {
      return new Response('bad request', { status: 400, headers: cors });
    }
  },
};
