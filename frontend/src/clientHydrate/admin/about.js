function qs(id) {
	return document.getElementById(id);
}

async function apiJson(path, options = {}) {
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

async function apiJsonOrThrow(path, options = {}) {
	const { res, data } = await apiJson(path, options);
	if (!res.ok) {
		const err = new Error('Request failed');
		err.status = res.status;
		err.data = data;
		throw err;
	}
	return data;
}

async function apiUpload(path, formData) {
	const res = await fetch(path, {
		method: 'POST',
		body: formData,
		credentials: 'include',
		headers: {
			Accept: 'application/json',
		},
	});
	let data = null;
	try {
		data = await res.json();
	} catch {
		data = null;
	}
	if (!res.ok) {
		const err = new Error('Upload failed');
		err.status = res.status;
		err.data = data;
		throw err;
	}
	return data;
}

async function requireSession() {
	try {
		const { res } = await apiJson('/api/admin/auth/me', { method: 'GET' });
		if (res.ok) return true;
		if (res.status === 401 || res.status === 403) {
			window.location.href = '/admin/auth';
			return false;
		}
		return true;
	} catch {
		window.location.href = '/admin/auth';
		return false;
	}
}

function escapeHtml(value) {
	return String(value || '')
		.replaceAll('&', '&amp;')
		.replaceAll('<', '&lt;')
		.replaceAll('>', '&gt;')
		.replaceAll('"', '&quot;')
		.replaceAll("'", '&#039;');
}

function newId() {
	return `person-${Date.now()}-${Math.random().toString(16).slice(2)}`;
}

const personSelect = qs('personSelect');
const addPersonBtn = qs('addPersonBtn');
const deletePersonBtn = qs('deletePersonBtn');

const personName = qs('personName');
const personRole = qs('personRole');
const personBio = qs('personBio');

const uploadPortraitBtn = qs('uploadPortraitBtn');
const clearPortraitBtn = qs('clearPortraitBtn');
const portraitFile = qs('portraitFile');
const portraitFileName = qs('portraitFileName');
const portraitPreview = qs('portraitPreview');
const portraitPreviewEmpty = qs('portraitPreviewEmpty');

const sectionsList = qs('sectionsList');
const linksList = qs('linksList');
const addSectionBtn = qs('addSectionBtn');
const addLinkBtn = qs('addLinkBtn');

const saveBtn = qs('saveBtn');
const status = qs('status');

let model = null;
let selectedId = '';
let portraitsToDelete = new Set();

function normalizePerson(p) {
	const base = p && typeof p === 'object' ? p : {};
	return {
		id: String(base.id || newId()),
		enabled: base.enabled !== false,
		name: String(base.name || ''),
		role: String(base.role || ''),
		portraitImageFile: String(base.portraitImageFile || ''),
		bio: String(base.bio || ''),
		sections: Array.isArray(base.sections) ? base.sections : [],
		links: Array.isArray(base.links) ? base.links : [],
		pendingUpload: null,
		pendingPreviewUrl: '',
		pendingUploadName: '',
	};
}

function clearPending(person) {
	if (!person) return;
	try {
		if (person.pendingPreviewUrl) URL.revokeObjectURL(person.pendingPreviewUrl);
	} catch {}
	person.pendingUpload = null;
	person.pendingPreviewUrl = '';
	person.pendingUploadName = '';
}

function getSelected() {
	return model?.people?.find((p) => p.id === selectedId) || null;
}

function ensureSelected() {
	if (!model || !Array.isArray(model.people)) return;
	if (selectedId && model.people.some((p) => p.id === selectedId)) return;
	selectedId = model.people[0]?.id || '';
}

function renderSelect() {
	if (!personSelect) return;
	const people = Array.isArray(model?.people) ? model.people : [];
	personSelect.innerHTML = people
		.map((p) => {
			const title = (p.name || '').trim() || 'Untitled';
			return `<option value="${escapeHtml(p.id)}">${escapeHtml(title)}</option>`;
		})
		.join('');
	personSelect.value = selectedId;
}

function renderPortrait(person) {
	if (portraitFileName) {
		portraitFileName.textContent = person?.pendingUploadName
			? `Selected: ${person.pendingUploadName}`
			: person?.portraitImageFile
				? `Saved: ${person.portraitImageFile}`
				: '';
	}

	if (!portraitPreview || !portraitPreviewEmpty) return;

	if (person?.pendingPreviewUrl) {
		portraitPreview.src = person.pendingPreviewUrl;
		portraitPreview.style.display = 'block';
		portraitPreviewEmpty.style.display = 'none';
		return;
	}

	if (person?.portraitImageFile) {
		portraitPreview.src = `/media/thumb/${person.portraitImageFile}.webp?v=${Date.now()}`;
		portraitPreview.style.display = 'block';
		portraitPreviewEmpty.style.display = 'none';
	} else {
		portraitPreview.src = '';
		portraitPreview.style.display = 'none';
		portraitPreviewEmpty.style.display = 'block';
	}
}

function renderSections(person) {
	if (!sectionsList) return;
	sectionsList.innerHTML = '';
	const sections = Array.isArray(person?.sections) ? person.sections : [];
	if (sections.length === 0) {
		sectionsList.append(document.createTextNode(''));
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
			renderSections(person);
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
		sectionsList.append(wrap);
	});
}

function renderLinks(person) {
	if (!linksList) return;
	linksList.innerHTML = '';
	const links = Array.isArray(person?.links) ? person.links : [];
	if (links.length === 0) {
		linksList.append(document.createTextNode(''));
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
			renderLinks(person);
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
		linksList.append(wrap);
	});
}

function render() {
	const people = Array.isArray(model?.people) ? model.people : [];
	const hasPeople = people.length > 0;
	if (personSelect) personSelect.disabled = !hasPeople;
	if (deletePersonBtn) deletePersonBtn.disabled = !hasPeople;

	if (!hasPeople) {
		selectedId = '';
		if (personName) personName.value = '';
		if (personRole) personRole.value = '';
		if (personBio) personBio.value = '';
		renderPortrait(null);
		if (sectionsList) sectionsList.innerHTML = '';
		if (linksList) linksList.innerHTML = '';
		renderSelect();
		return;
	}

	ensureSelected();
	renderSelect();
	const person = getSelected();
	if (!person) return;

	if (personName) personName.value = person.name || '';
	if (personRole) personRole.value = person.role || '';
	if (personBio) personBio.value = person.bio || '';
	renderPortrait(person);
	renderSections(person);
	renderLinks(person);
}

function syncSelectedFromForm() {
	const person = getSelected();
	if (!person) return;
	if (personName) person.name = personName.value;
	if (personRole) person.role = personRole.value;
	if (personBio) person.bio = personBio.value;
}

async function loadAbout() {
	if (!(await requireSession())) return;
	try {
		model = await apiJsonOrThrow('/api/content/about', { method: 'GET' });
	} catch (e) {
		if (e && typeof e === 'object' && 'status' in e && e.status === 401) {
			window.location.href = '/admin/auth';
			return;
		}
		throw new Error('Failed to load about');
	}
	if (!Array.isArray(model.people)) model.people = [];
	model.people = model.people.map(normalizePerson);
	portraitsToDelete = new Set();
	selectedId = model.people[0]?.id || '';
	render();
}

async function replacePortrait(existingKey, fileObj) {
	const form = new FormData();
	form.append('file', fileObj);
	return await apiUpload(`/api/images/${encodeURIComponent(existingKey)}/replace`, form);
}

async function uploadPortrait(fileObj, title) {
	const form = new FormData();
	form.append('file', fileObj);
	if (title != null) form.append('title', title);
	form.append('category', 'portrait');
	form.append('isPublished', 'true');
	form.append('isFeatured', 'false');
	return await apiUpload('/api/upload', form);
}

async function deleteImage(fileBase) {
	const { res } = await apiJson(`/api/images/${encodeURIComponent(fileBase)}`, { method: 'DELETE' });
	if (!res.ok && res.status !== 404) {
		const err = new Error('Delete failed');
		err.status = res.status;
		throw err;
	}
	return true;
}

async function uploadPendingPortraits() {
	if (!model || !Array.isArray(model.people)) return;
	for (const person of model.people) {
		if (!person?.pendingUpload) continue;
		const existingKey = String(person.portraitImageFile || '').trim();
		if (existingKey) {
			try {
				await replacePortrait(existingKey, person.pendingUpload);
			} catch (e) {
				if (e && typeof e === 'object' && 'status' in e && e.status === 401) {
					window.location.href = '/admin/auth';
					return;
				}
				throw new Error('Replace failed');
			}
		} else {
			let resp;
			try {
				resp = await uploadPortrait(person.pendingUpload, person.name || 'Portrait');
			} catch (e) {
				if (e && typeof e === 'object' && 'status' in e && e.status === 401) {
					window.location.href = '/admin/auth';
					return;
				}
				throw new Error('Upload failed');
			}
			if (resp && typeof resp === 'object' && 'file' in resp) {
				person.portraitImageFile = String(resp.file || '');
			}
		}
		clearPending(person);
	}
}

async function deleteUnreferencedPortraits() {
	if (!portraitsToDelete || portraitsToDelete.size === 0) return;
	const referenced = new Set();
	if (model && Array.isArray(model.people)) {
		for (const p of model.people) {
			const key = String(p?.portraitImageFile || '').trim();
			if (key) referenced.add(key);
		}
	}

	for (const key of Array.from(portraitsToDelete)) {
		if (!key || referenced.has(key)) continue;
		try {
			await deleteImage(key);
			portraitsToDelete.delete(key);
		} catch (err) {
			if (err && typeof err === 'object' && 'status' in err && err.status === 401) {
				window.location.href = '/admin/auth';
				return;
			}
			// Keep going
		}
	}
}

async function saveAbout() {
	syncSelectedFromForm();
	if (status) status.textContent = 'Saving...';
	try {
		if (!(await requireSession())) return;
		await uploadPendingPortraits();
		await apiJsonOrThrow('/api/content/about', {
			method: 'POST',
			headers: { 'Content-Type': 'application/json' },
			body: JSON.stringify(model),
		});
		await deleteUnreferencedPortraits();
	} catch (e) {
		if (e && typeof e === 'object' && 'status' in e && e.status === 401) {
			window.location.href = '/admin/auth';
			return;
		}
		if (status) status.textContent = 'Save failed.';
		return;
	}
	if (status) status.textContent = 'Saved.';
	setTimeout(() => {
		if (status) status.textContent = '';
	}, 1500);
}

function handleSelectedPortraitFile(fileObj) {
	if (!fileObj) return;
	if (!model) model = { hero: { enabled: true, title: 'About', subtitle: '' }, people: [] };
	if (!Array.isArray(model.people)) model.people = [];

	let person = getSelected();
	if (!person) {
		const id = newId();
		const seeded = normalizePerson({
			id,
			name: personName?.value || '',
			role: personRole?.value || '',
			bio: personBio?.value || '',
			portraitImageFile: '',
			sections: [{ enabled: false, title: 'My Process', body: '' }],
			links: [{ enabled: false, label: 'Press Kit', url: '' }],
		});
		model.people.push(seeded);
		selectedId = id;
		person = seeded;
		renderSelect();
	} else {
		syncSelectedFromForm();
	}

	if (!person) return;
	clearPending(person);
	person.pendingUpload = fileObj;
	person.pendingPreviewUrl = URL.createObjectURL(fileObj);
	person.pendingUploadName = fileObj.name || '';
	renderPortrait(person);
	renderSelect();
	if (status) status.textContent = 'Portrait selected. It will upload when you save.';
	setTimeout(() => {
		if (status && status.textContent === 'Portrait selected. It will upload when you save.') status.textContent = '';
	}, 1800);
}

function init() {
	if (personSelect) {
		personSelect.addEventListener('change', () => {
			syncSelectedFromForm();
			selectedId = personSelect.value;
			render();
		});
	}

	if (addPersonBtn)
		addPersonBtn.addEventListener('click', () => {
			if (!model) return;
			syncSelectedFromForm();
			if (!Array.isArray(model.people)) model.people = [];
			const id = newId();
			model.people.push(
				normalizePerson({
					id,
					enabled: true,
					name: '',
					role: '',
					portraitImageFile: '',
					bio: '',
					sections: [{ enabled: false, title: 'My Process', body: '' }],
					links: [{ enabled: false, label: 'Press Kit', url: '' }],
				})
			);
			selectedId = id;
			render();
		});

	if (deletePersonBtn)
		deletePersonBtn.addEventListener('click', async () => {
			if (!model || !Array.isArray(model.people) || model.people.length === 0) return;
			const idx = model.people.findIndex((p) => p.id === selectedId);
			if (idx < 0) return;

			const person = model.people[idx];
			const label = (person?.name || '').trim() || 'Untitled';
			const ok = window.confirm(`Delete "${label}"? This cannot be undone.`);
			if (!ok) return;

			if (status) status.textContent = 'Deleting...';

			const portraitToDelete = String(person?.portraitImageFile || '').trim();
			if (portraitToDelete) {
				try {
					await deleteImage(portraitToDelete);
				} catch (err) {
					if (err && typeof err === 'object' && 'status' in err && err.status === 401) {
						window.location.href = '/admin/auth';
						return;
					}
				}
			}

			clearPending(person);
			model.people.splice(idx, 1);
			selectedId = model.people[Math.max(0, idx - 1)]?.id || '';
			render();
			await saveAbout();
		});

	;[personName, personRole, personBio].filter(Boolean).forEach((el) => {
		el.addEventListener('input', () => syncSelectedFromForm());
	});

	if (addSectionBtn)
		addSectionBtn.addEventListener('click', () => {
			const person = getSelected();
			if (!person) return;
			if (!Array.isArray(person.sections)) person.sections = [];
			person.sections.push({ enabled: false, title: '', body: '' });
			renderSections(person);
		});

	if (addLinkBtn)
		addLinkBtn.addEventListener('click', () => {
			const person = getSelected();
			if (!person) return;
			if (!Array.isArray(person.links)) person.links = [];
			person.links.push({ enabled: false, label: '', url: '' });
			renderLinks(person);
		});

	if (uploadPortraitBtn) {
		uploadPortraitBtn.addEventListener('click', (e) => {
			e?.preventDefault?.();
			if (portraitFile && typeof portraitFile.click === 'function') portraitFile.click();
		});
	}

	if (portraitFile)
		portraitFile.addEventListener('change', (e) => {
			const fileObj = e.target.files && e.target.files[0];
			if (!fileObj) return;
			handleSelectedPortraitFile(fileObj);
			e.target.value = '';
		});

	if (clearPortraitBtn)
		clearPortraitBtn.addEventListener('click', () => {
			const person = getSelected();
			if (!person) return;
			const existing = String(person.portraitImageFile || '').trim();
			if (existing) portraitsToDelete.add(existing);
			clearPending(person);
			person.portraitImageFile = '';
			renderPortrait(person);
			renderSelect();
		});

	if (saveBtn) saveBtn.addEventListener('click', () => saveAbout());

	loadAbout().catch(() => {});
}

if (document.readyState === 'loading') {
	document.addEventListener('DOMContentLoaded', init);
} else {
	init();
}
