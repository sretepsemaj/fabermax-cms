export function escapeHtml(value) {
	return String(value || '')
		.replaceAll('&', '&amp;')
		.replaceAll('<', '&lt;')
		.replaceAll('>', '&gt;')
		.replaceAll('"', '&quot;')
		.replaceAll("'", '&#039;');
}

export function renderSelect(nodes, stories, selectedId) {
	nodes.storySelect.innerHTML = stories
		.map((story) => {
			const label = (story.title || '').trim() || 'Untitled';
			return `<option value="${escapeHtml(story.id)}">${escapeHtml(label)}</option>`;
		})
		.join('');
	if (selectedId) nodes.storySelect.value = selectedId;
}

export function renderPreview(nodes, current) {
	nodes.imageFileEl.textContent = current?.imageFile ? `Saved image: ${current.imageFile}` : '';

	if (current?.pendingPreviewUrl) {
		nodes.imagePreview.src = current.pendingPreviewUrl;
		nodes.imagePreview.style.display = 'block';
		nodes.imagePreviewEmpty.style.display = 'none';
		return;
	}

	if (current?.imageFile) {
		nodes.imagePreview.src = `/media/webp/${current.imageFile}.webp?v=${Date.now()}`;
		nodes.imagePreview.style.display = 'block';
		nodes.imagePreviewEmpty.style.display = 'none';
		return;
	}

	nodes.imagePreview.src = '';
	nodes.imagePreview.style.display = 'none';
	nodes.imagePreviewEmpty.style.display = 'block';
}

export function renderAll(nodes, state, current) {
	const hasStories = state.stories.length > 0;
	nodes.storySelect.disabled = !hasStories;
	if (nodes.deleteStoryBtn) nodes.deleteStoryBtn.disabled = !hasStories;
	if (nodes.clearImageBtn) nodes.clearImageBtn.disabled = !hasStories;

	renderSelect(nodes, state.stories, state.selectedId);

	if (!hasStories) {
		nodes.storyTitle.value = '';
		nodes.storyBody.value = '';
		nodes.materialNote.value = '';
		renderPreview(nodes, null);
		return;
	}

	if (!current) return;

	nodes.storyTitle.value = current.title || '';
	nodes.storyBody.value = current.body || '';
	nodes.materialNote.value = current.materialNote || '';
	renderPreview(nodes, current);
}
