import type { APIRoute } from 'astro';

import type { ContactConfig } from '../../../../lib/types';
import { normalizeApiBase, resolveApiBaseUrl } from '../../../../lib/api';

function readBoolField(form: FormData, name: string): boolean {
	const values = form.getAll(name);
	for (const v of values) {
		if (String(v) === 'true') return true;
	}
	return false;
}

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

function parseSocialLinks(form: FormData): Array<{ enabled: boolean; platform: string; label: string; url: string }> {
	const indices = new Set<number>();
	for (const [key] of form.entries()) {
		const m = /^socialLinks\.(\d+)\./.exec(key);
		if (m) indices.add(Number(m[1]));
	}

	return Array.from(indices)
		.filter((n) => Number.isFinite(n))
		.sort((a, b) => a - b)
		.map((idx) => {
			return {
				enabled: readBoolField(form, `socialLinks.${idx}.enabled`),
				platform: String(form.get(`socialLinks.${idx}.platform`) || '').trim(),
				label: String(form.get(`socialLinks.${idx}.label`) || '').trim(),
				url: String(form.get(`socialLinks.${idx}.url`) || '').trim(),
			};
		});
}

export const POST: APIRoute = async ({ request, url, redirect }) => {
	const form = await request.formData();

	const payload: ContactConfig = {
		intro: {
			enabled: readBoolField(form, 'intro.enabled'),
			value: String(form.get('intro.value') || '').trim(),
		},
		name: {
			enabled: readBoolField(form, 'name.enabled'),
			label: String(form.get('name.label') || '').trim(),
			value: String(form.get('name.value') || '').trim(),
		},
		email: {
			enabled: readBoolField(form, 'email.enabled'),
			label: String(form.get('email.label') || '').trim(),
			value: String(form.get('email.value') || '').trim(),
		},
		phone: {
			enabled: readBoolField(form, 'phone.enabled'),
			label: String(form.get('phone.label') || '').trim(),
			display: String(form.get('phone.display') || '').trim(),
			tel: String(form.get('phone.tel') || '').trim(),
		},
		address: {
			enabled: readBoolField(form, 'address.enabled'),
			label: String(form.get('address.label') || '').trim(),
			line1: String(form.get('address.line1') || '').trim(),
			line2: String(form.get('address.line2') || '').trim(),
			city: String(form.get('address.city') || '').trim(),
			state: String(form.get('address.state') || '').trim(),
			zip: String(form.get('address.zip') || '').trim(),
			country: String(form.get('address.country') || '').trim(),
		},
		hours: {
			enabled: readBoolField(form, 'hours.enabled'),
			label: String(form.get('hours.label') || '').trim(),
			weekly: {
				mon: String(form.get('hours.weekly.mon') || '').trim(),
				tue: String(form.get('hours.weekly.tue') || '').trim(),
				wed: String(form.get('hours.weekly.wed') || '').trim(),
				thu: String(form.get('hours.weekly.thu') || '').trim(),
				fri: String(form.get('hours.weekly.fri') || '').trim(),
				sat: String(form.get('hours.weekly.sat') || '').trim(),
				sun: String(form.get('hours.weekly.sun') || '').trim(),
			},
		},
		socialLinks: parseSocialLinks(form),
		options: {
			showMapLink: readBoolField(form, 'options.showMapLink'),
			showContactForm: readBoolField(form, 'options.showContactForm'),
		},
	};

	const apiBaseUrl = resolveSsrApiBaseUrl(url.origin);
	const saveUrl = joinUrl(apiBaseUrl, '/admin/content/contact');

	await fetch(saveUrl, {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
			cookie: request.headers.get('cookie') ?? '',
		},
		body: JSON.stringify(payload),
		credentials: 'include',
	});

	return redirect('/admin/contact', 303);
};
