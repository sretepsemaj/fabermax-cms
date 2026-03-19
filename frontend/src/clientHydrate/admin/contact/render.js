function el(tag, attrs = {}, children = []) {
	const node = document.createElement(tag);
	for (const [k, v] of Object.entries(attrs)) {
		if (k === 'class') node.className = v;
		else if (k.startsWith('on') && typeof v === 'function') node.addEventListener(k.slice(2), v);
		else if (k === 'checked') node.checked = Boolean(v);
		else node.setAttribute(k, v);
	}
	for (const child of children) node.append(child);
	return node;
}

export function renderSocialLinks(nodes, model) {
	if (!nodes.socialList) return;
	nodes.socialList.innerHTML = '';

	const links = Array.isArray(model?.socialLinks) ? model.socialLinks : [];
	if (links.length === 0) {
		nodes.socialList.append(el('div', { class: 'text-sm text-gray-600' }, ['No social links. Click “Add link”.']));
		return;
	}

	links.forEach((link, idx) => {
		const row = el('div', { class: 'grid grid-cols-1 gap-2 rounded border p-3 sm:grid-cols-5 sm:items-end' });

		const enabledWrap = el('label', { class: 'flex items-center gap-2 text-sm sm:col-span-1' }, [
			el('input', { type: 'checkbox' }),
			el('span', {}, ['Enabled']),
		]);
		enabledWrap.querySelector('input').checked = Boolean(link.enabled);
		enabledWrap.querySelector('input').addEventListener('change', (e) => {
			link.enabled = e.target.checked;
		});

		const platform = el('div', { class: 'sm:col-span-1' }, [
			el('label', { class: 'block text-sm font-medium' }, ['Platform']),
			el('input', { class: 'mt-1 block w-full rounded border p-2 text-sm', type: 'text', value: link.platform || '' }),
		]);
		platform.querySelector('input').addEventListener('input', (e) => (link.platform = e.target.value));

		const label = el('div', { class: 'sm:col-span-1' }, [
			el('label', { class: 'block text-sm font-medium' }, ['Label']),
			el('input', { class: 'mt-1 block w-full rounded border p-2 text-sm', type: 'text', value: link.label || '' }),
		]);
		label.querySelector('input').addEventListener('input', (e) => (link.label = e.target.value));

		const url = el('div', { class: 'sm:col-span-2' }, [
			el('label', { class: 'block text-sm font-medium' }, ['URL']),
			el('input', {
				class: 'mt-1 block w-full rounded border p-2 text-sm',
				type: 'url',
				placeholder: 'https://...',
				value: link.url || '',
			}),
		]);
		url.querySelector('input').addEventListener('input', (e) => (link.url = e.target.value));

		const removeBtn = el(
			'button',
			{ class: 'text-sm underline justify-self-start sm:col-span-5', type: 'button' },
			['Remove']
		);
		removeBtn.addEventListener('click', () => {
			links.splice(idx, 1);
			renderSocialLinks(nodes, model);
		});

		row.append(enabledWrap, platform, label, url, removeBtn);
		nodes.socialList.append(row);
	});
}
