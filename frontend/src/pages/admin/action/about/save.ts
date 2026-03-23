import type { APIRoute } from 'astro';

import type { AboutConfig } from '../../../../lib/types';
import { normalizeApiBase, resolveApiBaseUrl } from '../../../../lib/api';

function joinUrl(base: string, path: string): string {
	const b = base.endsWith('/') ? base : `${base}/`;
	const p = path.startsWith('/') ? path.slice(1) : path;
	return `${b}${p}`;
}

function resolveSsrApiBaseUrl(origin: string): string {
	const base = resolveApiBaseUrl(undefined);
	const normalized = normalizeApiBase(base);
	if (normalized) {
		if (normalized.startsWith('/')) return `${origin}${normalized}`;
		return normalized;
	}
	return `${origin.replace(/\/$/, '')}/api`;
}

function parseSections(form: FormData): Array<{ enabled: boolean; title: string; body: string }> {
	const indices = new Set<number>();
	for (const [key] of form.entries()) {
		const m = /^sections\.(\d+)\./.exec(key);
		if (m) indices.add(Number(m[1]));
	}
	return Array.from(indices)
		.filter((n) => Number.isFinite(n))
		.sort((a, b) => a - b)
		.map((idx) => {
			return {
				enabled: form.get(`sections.${idx}.enabled`) === 'true',
				title: String(form.get(`sections.${idx}.title`) || '').trim(),
				body: String(form.get(`sections.${idx}.body`) || '').trim(),
			};
		});
}

function parseLinks(form: FormData): Array<{ enabled: boolean; label: string; url: string }> {
	const indices = new Set<number>();
	for (const [key] of form.entries()) {
		const m = /^links\.(\d+)\./.exec(key);
		if (m) indices.add(Number(m[1]));
	}
	return Array.from(indices)
		.filter((n) => Number.isFinite(n))
		.sort((a, b) => a - b)
		.map((idx) => {
			return {
				enabled: form.get(`links.${idx}.enabled`) === 'true',
				label: String(form.get(`links.${idx}.label`) || '').trim(),
				url: String(form.get(`links.${idx}.url`) || '').trim(),
			};
		});
}

export const POST: APIRoute = async ({ request, url, redirect }) => {
	const form = await request.formData();
	const personId = String(form.get('personId') || '').trim();
	if (!personId) return redirect('/admin/about', 303);

	const apiBaseUrl = resolveSsrApiBaseUrl(url.origin);
	const cookie = request.headers.get('cookie') ?? '';

	// Load latest About model so we only patch the selected person.
	const getUrl = joinUrl(apiBaseUrl, '/admin/content/about');
	const getResp = await fetch(getUrl, {
		method: 'GET',
		headers: { cookie },
		credentials: 'include',
	});
	if (!getResp.ok) return redirect(`/admin/about?personId=${encodeURIComponent(personId)}`, 303);
	const model = (await getResp.json()) as AboutConfig;

	// Patch hero
	if (model && typeof model === 'object' && model.hero) {
		model.hero.enabled = form.get('hero.enabled') === 'true';
		model.hero.title = String(form.get('hero.title') || '').trim();
		model.hero.subtitle = String(form.get('hero.subtitle') || '').trim();
	}

	// Patch selected person
	const people = Array.isArray(model?.people) ? model.people : [];
	const person = people.find((p) => String(p?.id || '').trim() === personId);
	if (!person) return redirect('/admin/about', 303);

	person.enabled = form.get('person.enabled') === 'true';
	person.name = String(form.get('person.name') || '').trim();
	person.role = String(form.get('person.role') || '').trim();
	person.bio = String(form.get('person.bio') || '').trim();	
	person.sections = parseSections(form);
	person.links = parseLinks(form);

	// If a portrait was provided, upload it first (it updates portraitImageFile in the DB)
	const portrait = form.get('portraitFile');
	if (portrait instanceof File && portrait.size > 0) {
		const upForm = new FormData();
		upForm.append('personId', personId);
		upForm.append('file', portrait, portrait.name);

		const upUrl = joinUrl(apiBaseUrl, '/admin/content/about/portrait/upload');
		await fetch(upUrl, {
			method: 'POST',
			headers: { cookie },
			body: upForm,
			credentials: 'include',
		});

		// Refresh to get the new portraitImageFile path.
		const refreshed = await fetch(getUrl, {
			method: 'GET',
			headers: { cookie },
			credentials: 'include',
		});
		if (refreshed.ok) {
			const latest = (await refreshed.json()) as AboutConfig;
			if (latest && Array.isArray(latest.people)) {
				const latestPerson = latest.people.find((p) => String(p?.id || '').trim() === personId);
				if (latestPerson && typeof latestPerson.portraitImageFile === 'string') {
					person.portraitImageFile = latestPerson.portraitImageFile;
				}
			}
		}
	}

	// Save final About JSON
	const saveUrl = joinUrl(apiBaseUrl, '/admin/content/about');
	await fetch(saveUrl, {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
			cookie,
		},
		body: JSON.stringify(model),
		credentials: 'include',
	});

	return redirect(`/admin/about?personId=${encodeURIComponent(personId)}`, 303);
};
