export function escapeHtml(value) {
	return String(value || '')
		.replaceAll('&', '&amp;')
		.replaceAll('<', '&lt;')
		.replaceAll('>', '&gt;')
		.replaceAll('"', '&quot;')
		.replaceAll("'", '&#039;');
}

export function renderSelect(nodes, model, selectedId) {
	if (!nodes.personSelect) return;
	const people = Array.isArray(model?.people) ? model.people : [];
	nodes.personSelect.innerHTML = people
		.map((p) => {
			const title = (p.name || '').trim() || 'Untitled';
			return `<option value="${escapeHtml(p.id)}">${escapeHtml(title)}</option>`;
		})
		.join('');
	nodes.personSelect.value = selectedId;
}

export function renderPortrait(nodes, person) {
	if (nodes.portraitFileName) {
		nodes.portraitFileName.textContent = person?.pendingUploadName
			? `Selected: ${person.pendingUploadName}`
			: person?.portraitImageFile
				? `Saved: ${person.portraitImageFile}`
				: '';
	}

	if (!nodes.portraitPreview || !nodes.portraitPreviewEmpty) return;

	if (person?.pendingPreviewUrl) {
		nodes.portraitPreview.src = person.pendingPreviewUrl;
		nodes.portraitPreview.style.display = 'block';
		nodes.portraitPreviewEmpty.style.display = 'none';
		return;
	}

	if (person?.portraitImageFile) {
		nodes.portraitPreview.src = `/media/thumb/${person.portraitImageFile}.webp?v=${Date.now()}`;
		nodes.portraitPreview.style.display = 'block';
		nodes.portraitPreviewEmpty.style.display = 'none';
	} else {
		nodes.portraitPreview.src = '';
		nodes.portraitPreview.style.display = 'none';
		nodes.portraitPreviewEmpty.style.display = 'block';
	}
}

export function renderSections(nodes, person) {
	if (!nodes.sectionsList) return;
	nodes.sectionsList.innerHTML = '';
	const sections = Array.isArray(person?.sections) ? person.sections : [];
	if (sections.length === 0) {
		nodes.sectionsList.append(document.createTextNode(''));
		return;
	}
	sections.forEach((s, idx) => {
		const wrap = document.createElement('div');
		wrap.className = 'rounded border p-3 grid gap-2';

		const head = document.createElement('div');
		head.className = 'flex items-center justify-between gap-3';
		const left = document.createElement('label');
		left.className = 'flex items-center gap-2 text-sm';
		const cb = document.createElement('input');
		cb.type = 'checkbox';
		cb.checked = Boolean(s.enabled);
		cb.addEventListener('change', (e) => (s.enabled = e.target.checked));
		left.append(cb, document.createTextNode('Enabled'));

		const remove = document.createElement('button');
		remove.type = 'button';
		remove.className = 'text-sm underline';
		remove.textContent = 'Remove';
		remove.addEventListener('click', () => {
			sections.splice(idx, 1);
			renderSections(nodes, person);
		});

		head.append(left, remove);

		const title = document.createElement('input');
		title.className = 'mt-1 block w-full rounded border p-2 text-sm';
		title.type = 'text';
		title.placeholder = 'Section title';
		title.value = s.title || '';
		title.addEventListener('input', (e) => (s.title = e.target.value));

		const body = document.createElement('textarea');
		body.className = 'mt-1 block w-full rounded border p-2 text-sm';
		body.rows = 4;
		body.placeholder = 'Section body...';
		body.value = s.body || '';
		body.addEventListener('input', (e) => (s.body = e.target.value));

		wrap.append(head, title, body);
		nodes.sectionsList.append(wrap);
	});
}

export function renderLinks(nodes, person) {
	if (!nodes.linksList) return;
	nodes.linksList.innerHTML = '';
	const links = Array.isArray(person?.links) ? person.links : [];
	if (links.length === 0) {
		nodes.linksList.append(document.createTextNode(''));
		return;
	}
	links.forEach((l, idx) => {
		const wrap = document.createElement('div');
		wrap.className = 'rounded border p-3 grid gap-2';

		const head = document.createElement('div');
		head.className = 'flex items-center justify-between gap-3';
		const left = document.createElement('label');
		left.className = 'flex items-center gap-2 text-sm';
		const cb = document.createElement('input');
		cb.type = 'checkbox';
		cb.checked = Boolean(l.enabled);
		cb.addEventListener('change', (e) => (l.enabled = e.target.checked));
		left.append(cb, document.createTextNode('Enabled'));

		const remove = document.createElement('button');
		remove.type = 'button';
		remove.className = 'text-sm underline';
		remove.textContent = 'Remove';
		remove.addEventListener('click', () => {
			links.splice(idx, 1);
			renderLinks(nodes, person);
		});

		head.append(left, remove);

		const label = document.createElement('input');
		label.className = 'mt-1 block w-full rounded border p-2 text-sm';
		label.type = 'text';
		label.placeholder = 'Label';
		label.value = l.label || '';
		label.addEventListener('input', (e) => (l.label = e.target.value));

		const url = document.createElement('input');
		url.className = 'mt-1 block w-full rounded border p-2 text-sm';
		url.type = 'url';
		url.placeholder = 'https://...';
		url.value = l.url || '';
		url.addEventListener('input', (e) => (l.url = e.target.value));

		wrap.append(head, label, url);
		nodes.linksList.append(wrap);
	});
}

export function renderAll(nodes, model, selectedId, selectedPerson) {
	const people = Array.isArray(model?.people) ? model.people : [];
	const hasPeople = people.length > 0;
	if (nodes.personSelect) nodes.personSelect.disabled = !hasPeople;
	if (nodes.deletePersonBtn) nodes.deletePersonBtn.disabled = !hasPeople;

	if (!hasPeople) {
		if (nodes.personName) nodes.personName.value = '';
		if (nodes.personRole) nodes.personRole.value = '';
		if (nodes.personBio) nodes.personBio.value = '';
		renderPortrait(nodes, null);
		if (nodes.sectionsList) nodes.sectionsList.innerHTML = '';
		if (nodes.linksList) nodes.linksList.innerHTML = '';
		renderSelect(nodes, model, selectedId);
		return;
	}

	renderSelect(nodes, model, selectedId);
	const person = selectedPerson;
	if (!person) return;

	if (nodes.personName) nodes.personName.value = person.name || '';
	if (nodes.personRole) nodes.personRole.value = person.role || '';
	if (nodes.personBio) nodes.personBio.value = person.bio || '';
	renderPortrait(nodes, person);
	renderSections(nodes, person);
	renderLinks(nodes, person);
}
