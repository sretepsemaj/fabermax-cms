import { AsyncLocalStorage } from 'node:async_hooks';

// Server only. The backend picks the site from the address the browser used
// (<slug>.cms.fabermax.com) and checks the login cookie against it, so every
// API call made while rendering a page must carry both. src/middleware.ts runs
// each request inside this store; apiFetch adds the headers on the server.

export type ForwardedRequestHeaders = {
	'x-forwarded-host': string;
	'x-forwarded-proto': string;
	cookie: string;
};

const store = new AsyncLocalStorage<ForwardedRequestHeaders>();

declare global {
	// Read by lib/api.ts, which is also bundled for the browser and so cannot
	// import node:async_hooks itself.
	var __cmsForwardedRequestHeaders: (() => ForwardedRequestHeaders | undefined) | undefined;
}

globalThis.__cmsForwardedRequestHeaders = () => store.getStore();

export function runWithForwardedRequest<T>(request: Request, url: URL, render: () => T): T {
	return store.run(
		{
			'x-forwarded-host': url.host,
			'x-forwarded-proto': url.protocol.replace(/:$/, ''),
			cookie: request.headers.get('cookie') ?? '',
		},
		render,
	);
}

export function forwardedRequestHeaders(): Partial<ForwardedRequestHeaders> {
	return store.getStore() ?? {};
}
