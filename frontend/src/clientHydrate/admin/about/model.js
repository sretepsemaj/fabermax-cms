export function newId() {
	return `person-${Date.now()}-${Math.random().toString(16).slice(2)}`;
}

export function normalizePerson(p) {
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

export function clearPending(person) {
	if (!person) return;
	try {
		if (person.pendingPreviewUrl) URL.revokeObjectURL(person.pendingPreviewUrl);
	} catch {}
	person.pendingUpload = null;
	person.pendingPreviewUrl = '';
	person.pendingUploadName = '';
}

export function getSelected(model, selectedId) {
	return model?.people?.find((p) => p.id === selectedId) || null;
}

export function ensureSelected(model, selectedId) {
	if (!model || !Array.isArray(model.people)) return '';
	if (selectedId && model.people.some((p) => p.id === selectedId)) return selectedId;
	return model.people[0]?.id || '';
}

export function syncSelectedFromForm(person, nodes) {
	if (!person) return;
	if (nodes.personName) person.name = nodes.personName.value;
	if (nodes.personRole) person.role = nodes.personRole.value;
	if (nodes.personBio) person.bio = nodes.personBio.value;
}

export function ensureBaseModel(model) {
	if (model) return model;
	return { hero: { enabled: true, title: 'About', subtitle: '' }, people: [] };
}

export function ensurePeopleArray(model) {
	if (!model) return;
	if (!Array.isArray(model.people)) model.people = [];
}

export function seedPersonDefaults(partial = {}) {
	return {
		enabled: true,
		name: '',
		role: '',
		portraitImageFile: '',
		bio: '',
		sections: [{ enabled: false, title: 'My Process', body: '' }],
		links: [{ enabled: false, label: 'Press Kit', url: '' }],
		...partial,
	};
}
