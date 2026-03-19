import { deleteImage, replaceImage, uploadImage } from './api.js';
import { clearPending } from './model.js';

export function handleSelectedFile(file, state, nodes) {
	if (!file) return;

	let current = state.getSelected();
	if (!current) {
		const id = state.newId();
		const seeded = state.normalizeStory({
			id,
			title: nodes.storyTitle.value || '',
			body: nodes.storyBody.value || '',
			materialNote: nodes.materialNote.value || '',
			imageFile: '',
		});
		state.stories.push(seeded);
		state.selectedId = id;
		current = seeded;
	} else {
		state.syncSelectedFromForm();
	}

	clearPending(current);
	current.pendingUpload = file;
	current.pendingPreviewUrl = URL.createObjectURL(file);
	current.pendingUploadName = file.name || '';
	state.renderPreview(current);
	state.renderSelect();
}

export async function uploadPendingImages(state) {
	for (const story of state.stories) {
		if (!story.pendingUpload) continue;

		const existingKey = String(story.imageFile || '').trim();
		if (existingKey) {
			await replaceImage(existingKey, story.pendingUpload);
		} else {
			const resp = await uploadImage(story.pendingUpload);
			if (resp && typeof resp === 'object' && 'file' in resp) {
				story.imageFile = String(resp.file || '');
			}
		}

		clearPending(story);
	}
}

export async function deleteUnreferencedImages(state) {
	if (!state.imagesToDelete || state.imagesToDelete.size === 0) return;

	const referenced = new Set();
	for (const s of state.stories) {
		const key = String(s?.imageFile || '').trim();
		if (key) referenced.add(key);
	}

	for (const key of Array.from(state.imagesToDelete)) {
		if (!key || referenced.has(key)) continue;
		try {
			await deleteImage(key);
			state.imagesToDelete.delete(key);
		} catch (err) {
			if (state.redirectIfUnauthorized && state.redirectIfUnauthorized(err)) return;
			if (err && typeof err === 'object' && 'status' in err && err.status === 404) {
				state.imagesToDelete.delete(key);
				continue;
			}
			// Keep going
		}
	}
}
