const links = document.getElementById('siteNavLinks');
if (links) {
	fetch('/api/content/site', { headers: { Accept: 'application/json' } })
		.then((res) => (res.ok ? res.json() : null))
		.then((data) => {
			const items = Array.isArray(data?.navItems) ? data.navItems : [];
			const enabled = items.filter((it) => it && it.enabled !== false && typeof it.href === 'string');
			if (!enabled.length) return;

			links.innerHTML = '';
			for (const it of enabled) {
				const a = document.createElement('a');
				a.href = String(it.href);
				a.className = 'hover:underline';
				a.textContent = String(it.label || it.key || it.href);
				links.appendChild(a);
			}
		})
		.catch(() => {});
}
