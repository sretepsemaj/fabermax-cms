// The export page's repository buttons: save the address, test the connection.
export function initRepositoryActions(): void {
	const field = document.getElementById('export-repository') as HTMLInputElement | null;
	const status = document.getElementById('export-repository-status');
	const show = (message: string) => {
		if (status) status.textContent = message;
	};

	async function send(path: string, init: RequestInit): Promise<Record<string, any> | null> {
		const res = await fetch(`/api/admin/v1/export/${path}`, { credentials: 'include', ...init });
		const payload = await res.json().catch(() => null);
		if (!res.ok) throw new Error(payload?.error?.message || `Request failed (${res.status})`);
		return payload?.data ?? null;
	}

	document.querySelector('[data-repository-save]')?.addEventListener('click', async () => {
		const repository = field?.value.trim() || '';
		if (!repository) {
			show('Paste your repository address first.');
			return;
		}
		show('Saving...');
		try {
			await send('repository', {
				method: 'PUT',
				headers: { 'Content-Type': 'application/json' },
				body: JSON.stringify({ repository }),
			});
			show('Saved. Refreshing...');
			window.location.reload();
		} catch (error) {
			show(error instanceof Error ? error.message : 'Could not save the repository.');
		}
	});

	document.querySelector('[data-repository-check]')?.addEventListener('click', async () => {
		show('Testing the connection...');
		try {
			const data = await send('repository/check', { method: 'POST' });
			show(data?.result?.message || 'No answer from the check.');
		} catch (error) {
			show(error instanceof Error ? error.message : 'Could not test the connection.');
		}
	});
}
