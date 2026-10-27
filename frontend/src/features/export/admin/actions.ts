// The export page's buttons: preflight, build, deploy key, publish, copy key.
import { serializeExportBuildSettings } from './api';

export function initExportActions(): void {
	const status = document.getElementById('export-action-status');
	const deployStatus = document.getElementById('export-deploy-status');
	const buttons = document.querySelectorAll('[data-export-action]');

	async function runExportAction(action: string): Promise<void> {
		const origin = document.getElementById('export-site-url') as HTMLInputElement;
		const base = document.getElementById('export-base-path') as HTMLInputElement;
		if (action === 'build' && !origin.reportValidity()) {
			if (status) status.textContent = 'Enter a public HTTP(S) site origin before building.';
			return;
		}

		const endpoint = action === 'build'
			? '/api/admin/v1/export/build'
			: action === 'deploy-key'
				? '/api/admin/v1/export/deploy-key'
				: action === 'publish'
					? '/api/admin/v1/export/publish'
					: '/api/admin/v1/export/preflight';
		if (status) {
			status.textContent = action === 'build'
				? 'Creating build run...'
				: action === 'deploy-key'
					? 'Preparing deploy key...'
					: action === 'publish'
						? 'Exporting to GitHub...'
						: 'Running preflight...';
		}
		if (action === 'publish' && deployStatus) deployStatus.textContent = 'Exporting to GitHub...';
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
				const message = result.message || 'Export to GitHub blocked or failed.';
				if (status) status.textContent = message;
				if (deployStatus) deployStatus.textContent = message;
				return;
			}
			const message = result?.message || 'Export request finished. Check GitHub for repository and deployment status.';
			if (status) status.textContent = message;
			if (deployStatus) deployStatus.textContent = message;
			return;
		}
		if (status) status.textContent = 'Done. Refreshing...';
		window.location.reload();
	}

	buttons.forEach((button) => {
		button.addEventListener('click', async () => {
			const action = button instanceof HTMLElement ? button.dataset.exportAction || 'preflight' : 'preflight';
			try {
				await runExportAction(action);
			} catch (error) {
				const message = error instanceof Error ? error.message : 'Export action failed.';
				if (status) status.textContent = message;
				if (action === 'publish' && deployStatus) deployStatus.textContent = message;
			}
		});
	});

	document.querySelector('[data-copy-public-key]')?.addEventListener('click', async () => {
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
