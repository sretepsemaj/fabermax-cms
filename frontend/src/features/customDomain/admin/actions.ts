// The domain card's buttons: save or remove the domain, and check its DNS.
import type { CustomDomainCheck, DnsRecordCheck } from './api';

const URL = '/api/admin/v1/custom-domain';

async function send(path: string, init: RequestInit = {}): Promise<Record<string, any> | null> {
	const res = await fetch(`${URL}${path}`, { credentials: 'include', ...init });
	const payload = await res.json().catch(() => null);
	if (!res.ok) throw new Error(payload?.error?.message || `Request failed (${res.status})`);
	return payload?.data ?? null;
}

function element(tag: string, className: string, text = ''): HTMLElement {
	const node = document.createElement(tag);
	node.className = className;
	// DNS answers come from the outside world: always text, never HTML.
	node.textContent = text;
	return node;
}

function renderRecord(record: DnsRecordCheck, labels: DOMStringMap): HTMLElement {
	const good = record.ok;
	const badge = good ? `✓ ${labels.labelOk}` : record.required || record.found.length ? `✗ ${labels.labelFix}` : labels.labelOptional || '';
	const row = element('div', 'rounded-[var(--site-radius-input)] border border-[var(--admin-color-field-border)] px-3 py-2 text-sm');
	const head = element('div', 'flex flex-wrap items-baseline gap-x-3 gap-y-1');
	head.append(
		element('span', good ? 'font-semibold text-[var(--admin-color-success-text)]' : 'font-semibold text-[var(--site-color-text)]', badge),
		element('code', 'font-semibold', `${record.type}  ${record.name}`),
	);
	const values = element('div', 'mt-1 grid gap-0.5 break-all text-[var(--site-color-text-muted)]');
	values.append(
		element('div', '', `${labels.labelExpected}: ${record.expected.join(', ')}`),
		element('div', '', `${labels.labelFound}: ${record.found.join(', ') || labels.labelNothing}`),
	);
	row.append(head, values, element('p', 'mt-1 leading-6 text-[var(--site-color-text-muted)]', record.message));
	return row;
}

function renderCheck(results: HTMLElement, result: CustomDomainCheck): void {
	const labels = results.dataset;
	const warn = result.mail.status === 'changed';
	const mail = element(
		'p',
		warn
			? 'rounded border border-[var(--admin-color-warning-border)] bg-[var(--admin-color-warning-bg)] px-3 py-2 text-sm text-[var(--admin-color-warning-text)]'
			 : 'text-sm text-[var(--site-color-text-muted)]',
		`${labels.labelMail}: ${result.mail.message}`,
	);
	results.replaceChildren(
		element('p', 'text-sm font-semibold text-[var(--site-color-text)]', result.message),
		...result.records.map((record) => renderRecord(record, labels)),
		mail,
	);
}

export function initCustomDomainActions(): void {
	const field = document.getElementById('custom-domain') as HTMLInputElement | null;
	const status = document.getElementById('custom-domain-status');
	const results = document.getElementById('custom-domain-results');
	if (!field || !results) return;
	const show = (message: string) => {
		if (status) status.textContent = message;
	};

	async function check(): Promise<void> {
		show('Checking DNS...');
		try {
			const data = await send('/check', { method: 'POST' });
			renderCheck(results!, data?.result);
			show('');
		} catch (error) {
			show(error instanceof Error ? error.message : 'Could not check the domain.');
		}
	}

	document.querySelector('[data-custom-domain-save]')?.addEventListener('click', async () => {
		const domain = field.value.trim();
		if (!domain) {
			show('Type your domain first.');
			return;
		}
		show('Saving...');
		try {
			await send('', {
				method: 'PUT',
				headers: { 'Content-Type': 'application/json' },
				body: JSON.stringify({ domain }),
			});
			show('Saved. Refreshing...');
			window.location.reload();
		} catch (error) {
			show(error instanceof Error ? error.message : 'Could not save the domain.');
		}
	});

	document.querySelector('[data-custom-domain-check]')?.addEventListener('click', check);

	const remove = document.querySelector<HTMLElement>('[data-custom-domain-remove]');
	remove?.addEventListener('click', async () => {
		if (!window.confirm(remove.dataset.confirm || 'Stop using this domain?')) return;
		show('Removing...');
		try {
			await send('', { method: 'DELETE' });
			window.location.reload();
		} catch (error) {
			show(error instanceof Error ? error.message : 'Could not remove the domain.');
		}
	});

	// A saved domain is checked as soon as the page opens.
	if (results.dataset.domain) void check();
}
