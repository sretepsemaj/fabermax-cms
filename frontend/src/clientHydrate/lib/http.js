export async function fetchJson(path, options = {}) {
	const res = await fetch(path, {
		...options,
		credentials: 'include',
		headers: {
			Accept: 'application/json',
			...(options.headers || {}),
		},
	});

	let data = null;
	try {
		data = await res.json();
	} catch {
		data = null;
	}

	return { res, data };
}