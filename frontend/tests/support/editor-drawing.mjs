import fixture from '../designs/fixtures/mary/cms-live.json' with { type: 'json' };

// Existing full-editor control harnesses also exercise the new server-only public loads.
// Never let their newly enabled Picture First diagnostics contact a live service.
export function editorDrawingBackend() {
  globalThis.fetch = async (input, init) => {
    const request = new Request(input, init), path = new URL(request.url).pathname;
    if (request.method !== 'GET') throw Error('Editor diagnostics must not write');
    if (path.endsWith('/public/v1/pages')) return Response.json({ items: fixture.pages.filter(page => page.published) });
    if (path.endsWith('/public/v1/media')) return Response.json({ items: fixture.media });
    if (path.endsWith('/public/v1/footer')) return Response.json({ show_site_name: true });
    if (path === '/internal/picture-first/copies') return new Response(null, { status: 404 });
    throw Error('Unmocked editor request: ' + path);
  };
  return structuredClone(fixture.site);
}
