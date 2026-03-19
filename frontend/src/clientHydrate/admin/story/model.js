export function newId() {
	return `story-${Date.now()}-${Math.random().toString(16).slice(2)}`;
}

export function normalizeStory(s = {}) {
	return {
		id: String(s.id || newId()),
		title: String(s.title || ''),
		body: String(s.body || ''),
		materialNote: String(s.materialNote || ''),
		imageFile: String(s.imageFile || ''),
		pendingUpload: null,
		pendingPreviewUrl: '',
		pendingUploadName: '',
	};
}

export function toBackendStory(story) {
	return {
		id: String(story.id || ''),
		title: String(story.title || ''),
		body: String(story.body || ''),
		materialNote: String(story.materialNote || ''),
		imageFile: String(story.imageFile || ''),
	};
}

export function extractStoryItems(data) {
	if (Array.isArray(data)) return data;
	if (data && typeof data === 'object') {
		if (Array.isArray(data.items)) return data.items;
		if (Array.isArray(data.stories)) return data.stories;
	}
	return [];
}

export function ensureSelected(stories, selectedId) {
	if (selectedId && stories.some((s) => s.id === selectedId)) return selectedId;
	return stories[0]?.id || '';
}

export function getSelected(stories, selectedId) {
	return stories.find((s) => s.id === selectedId) || null;
}

export function syncSelectedFromForm(current, nodes) {
	if (!current) return;
	current.title = nodes.storyTitle.value || '';
	current.body = nodes.storyBody.value || '';
	current.materialNote = nodes.materialNote.value || '';
}

export function clearPending(current) {
	if (!current) return;
	try {
		if (current.pendingPreviewUrl) URL.revokeObjectURL(current.pendingPreviewUrl);
	} catch {}
	current.pendingUpload = null;
	current.pendingPreviewUrl = '';
	current.pendingUploadName = '';
}
