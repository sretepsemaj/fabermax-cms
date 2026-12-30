// The Publish screen's buttons: checks (preflight), build, deploy key, publish, copy key.
// Each says how it went next to itself, in the [data-export-status] of its own card.
import { serializeExportBuildSettings } from './api';

const WORKING: Record<string, string> = {
	build: 'Building…',
	'deploy-key': 'Making the deploy key…',
	publish: 'Publishing to GitHub…',
	preflight: 'Checking…',
};

export function initExportActions(): void {
	const fallback = document.getElementById('export-action-status');
	const deployStatus = document.getElementById('export-deploy-status');
	const buttons = document.querySelectorAll('[data-export-action]');
	const statusFor = (element: Element | null) =>
		element?.closest('details.admin-fold')?.querySelector<HTMLElement>('[data-export-status]') ?? fallback;

	async function runExportAction(action: string, status: HTMLElement | null): Promise<void> {
		const origin = document.getElementById('export-site-url') as HTMLInputElement;
		const base = document.getElementById('export-base-path') as HTMLInputElement;
		if (action === 'build' && !origin.checkValidity()) {
			const fold = origin.closest('details');
			if (fold) fold.open = true;
			origin.reportValidity();
			if (status) status.textContent = 'Enter the site address first.';
			return;
		}

		const endpoint = action === 'build'
			? '/api/admin/v1/export/build'
			: action === 'deploy-key'
				? '/api/admin/v1/export/deploy-key'
				: action === 'publish'
					? '/api/admin/v1/export/publish'
					: '/api/admin/v1/export/preflight';
		if (status) status.textContent = WORKING[action] ?? WORKING.preflight;
		const res = await fetch(endpoint, {
			method: 'POST',
			credentials: 'include',
			headers: action === 'build' ? { 'Content-Type': 'application/json' } : {},
			body: action === 'build' ? serializeExportBuildSettings({ public_site_url: origin.value, base_path: base.value }) : undefined,
		});
		if (!res.ok) {
			const payload = await res.json().catch(() => null);
			throw new Error(payload?.error?.message || `Request failed (${res.status})`);
		}
		if (action === 'publish') {
			const payload = await res.json();
			const result = payload?.data?.result;
			if (result?.status === 'blocked' || result?.status === 'failed') {
				if (status) status.textContent = result.message || 'Publishing did not go through.';
				return;
			}
			if (status) status.textContent = result?.message || 'Published. GitHub Pages puts it online in a minute or two.';
			return;
		}
		if (status) status.textContent = 'Done. Refreshing...';
		window.location.reload();
	}

	buttons.forEach((button) => {
		button.addEventListener('click', async () => {
			const action = button instanceof HTMLElement ? button.dataset.exportAction || 'preflight' : 'preflight';
			const status = action === 'publish' ? deployStatus : statusFor(button);
			try {
				await runExportAction(action, status);
			} catch (error) {
				if (status) status.textContent = error instanceof Error ? error.message : 'That did not work. Try again.';
			}
		});
	});

	const copy = document.querySelector('[data-copy-public-key]');
	copy?.addEventListener('click', async () => {
		const status = statusFor(copy);
		const field = document.getElementById('export-public-key');
		const value = field instanceof HTMLTextAreaElement ? field.value.trim() : '';
		if (!value) return;
		try {
			await navigator.clipboard.writeText(value);
			if (status) status.textContent = 'Public key copied. Add it to GitHub Deploy keys with write access.';
		} catch {
			if (field instanceof HTMLTextAreaElement) field.select();
			if (status) status.textContent = 'Copy failed. Select the public key text and copy it manually.';
		}
	});
}
