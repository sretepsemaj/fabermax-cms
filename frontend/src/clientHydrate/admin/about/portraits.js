import { clearPending, ensureBaseModel, ensurePeopleArray, getSelected, normalizePerson, newId, seedPersonDefaults, syncSelectedFromForm } from './model.js';
import { renderPortrait, renderSelect } from './render.js';
import { deleteImage, replacePortrait, uploadPortrait } from './api.js';

export async function uploadPendingPortraits(state) {
	const { model } = state;
	if (!model || !Array.isArray(model.people)) return;

	for (const person of model.people) {
		if (!person?.pendingUpload) continue;

		const existingKey = String(person.portraitImageFile || '').trim();
		if (existingKey) {
			await replacePortrait(existingKey, person.pendingUpload);
		} else {
			const resp = await uploadPortrait(person.pendingUpload, person.name || 'Portrait');
			if (resp && typeof resp === 'object' && 'file' in resp) {
				person.portraitImageFile = String(resp.file || '');
			}
		}

		clearPending(person);
	}
}

export async function deleteUnreferencedPortraits(state) {
	const { model, portraitsToDelete, redirectIfUnauthorized } = state;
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
			if (redirectIfUnauthorized && redirectIfUnauthorized(err)) return;
			// Keep going
		}
	}
}

export function handleSelectedPortraitFile(fileObj, state, nodes) {
	if (!fileObj) return;

	state.model = ensureBaseModel(state.model);
	ensurePeopleArray(state.model);

	let person = getSelected(state.model, state.selectedId);
	if (!person) {
		const id = newId();
		const seeded = normalizePerson(
			seedPersonDefaults({
				id,
				name: nodes.personName?.value || '',
				role: nodes.personRole?.value || '',
				bio: nodes.personBio?.value || '',
				portraitImageFile: '',
			})
		);
		state.model.people.push(seeded);
		state.selectedId = id;
		person = seeded;
		renderSelect(nodes, state.model, state.selectedId);
	} else {
		syncSelectedFromForm(person, nodes);
	}

	if (!person) return;

	clearPending(person);
	person.pendingUpload = fileObj;
	person.pendingPreviewUrl = URL.createObjectURL(fileObj);
	person.pendingUploadName = fileObj.name || '';

	renderPortrait(nodes, person);
	renderSelect(nodes, state.model, state.selectedId);
}
