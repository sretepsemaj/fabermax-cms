import { byId } from '../lib/dom.js';
import { setStatus } from '../lib/status.js';
import { requireSession, redirectIfUnauthorized } from '../lib/auth.js';

import { loadAboutApi, saveAboutApi, deleteImage } from './about/api.js';
import {
	clearPending,
	ensurePeopleArray,
	ensureSelected,
	getSelected,
	normalizePerson,
	newId,
	seedPersonDefaults,
	syncSelectedFromForm,
} from './about/model.js';
import { renderAll, renderLinks, renderPortrait, renderSections, renderSelect } from './about/render.js';
import { deleteUnreferencedPortraits, handleSelectedPortraitFile, uploadPendingPortraits } from './about/portraits.js';

function collectNodes() {
	return {
		personSelect: byId('personSelect'),
		addPersonBtn: byId('addPersonBtn'),
		deletePersonBtn: byId('deletePersonBtn'),

		personName: byId('personName'),
		personRole: byId('personRole'),
		personBio: byId('personBio'),

		uploadPortraitBtn: byId('uploadPortraitBtn'),
		clearPortraitBtn: byId('clearPortraitBtn'),
		portraitFile: byId('portraitFile'),
		portraitFileName: byId('portraitFileName'),
		portraitPreview: byId('portraitPreview'),
		portraitPreviewEmpty: byId('portraitPreviewEmpty'),

		sectionsList: byId('sectionsList'),
		linksList: byId('linksList'),
		addSectionBtn: byId('addSectionBtn'),
		addLinkBtn: byId('addLinkBtn'),

		saveBtn: byId('saveBtn'),
		status: byId('status'),
	};
}

function createState() {
	return {
		model: null,
		selectedId: '',
		portraitsToDelete: new Set(),
		redirectIfUnauthorized,
	};
}

function render(nodes, state) {
	ensurePeopleArray(state.model);
	state.selectedId = ensureSelected(state.model, state.selectedId);
	const selectedPerson = getSelected(state.model, state.selectedId);
	renderAll(nodes, state.model, state.selectedId, selectedPerson);
}

async function loadAbout(nodes, state) {
	if (!(await requireSession())) return;
	try {
		state.model = await loadAboutApi();
	} catch (e) {
		if (redirectIfUnauthorized(e)) return;
		throw new Error('Failed to load about');
	}

	ensurePeopleArray(state.model);
	state.model.people = state.model.people.map(normalizePerson);
	state.portraitsToDelete = new Set();
	state.selectedId = state.model.people[0]?.id || '';
	render(nodes, state);
}

async function saveAbout(nodes, state) {
	const person = getSelected(state.model, state.selectedId);
	syncSelectedFromForm(person, nodes);
	setStatus(nodes.status, 'Saving...');

	try {
		if (!(await requireSession())) return;
		await uploadPendingPortraits(state);
		await saveAboutApi(state.model);
		await deleteUnreferencedPortraits(state);
	} catch (e) {
		if (redirectIfUnauthorized(e)) return;
		setStatus(nodes.status, 'Save failed.');
		return;
	}

	setStatus(nodes.status, 'Saved.');
	setTimeout(() => {
		if (nodes.status && nodes.status.textContent === 'Saved.') setStatus(nodes.status, '');
	}, 1500);
}

function init() {
	const nodes = collectNodes();
	const state = createState();

	if (nodes.personSelect) {
		nodes.personSelect.addEventListener('change', () => {
			const person = getSelected(state.model, state.selectedId);
			syncSelectedFromForm(person, nodes);
			state.selectedId = nodes.personSelect.value;
			render(nodes, state);
		});
	}

	if (nodes.addPersonBtn)
		nodes.addPersonBtn.addEventListener('click', () => {
			if (!state.model) return;
			const person = getSelected(state.model, state.selectedId);
			syncSelectedFromForm(person, nodes);
			ensurePeopleArray(state.model);
			const id = newId();
			state.model.people.push(normalizePerson(seedPersonDefaults({ id })));
			state.selectedId = id;
			render(nodes, state);
		});

	if (nodes.deletePersonBtn)
		nodes.deletePersonBtn.addEventListener('click', async () => {
			if (!state.model || !Array.isArray(state.model.people) || state.model.people.length === 0) return;
			const idx = state.model.people.findIndex((p) => p.id === state.selectedId);
			if (idx < 0) return;

			const person = state.model.people[idx];
			const label = (person?.name || '').trim() || 'Untitled';
			const ok = window.confirm(`Delete "${label}"? This cannot be undone.`);
			if (!ok) return;

			setStatus(nodes.status, 'Deleting...');

			const portraitToDelete = String(person?.portraitImageFile || '').trim();
			if (portraitToDelete) {
				try {
					await deleteImage(portraitToDelete);
				} catch (err) {
					if (redirectIfUnauthorized(err)) return;
				}
			}

			clearPending(person);
			state.model.people.splice(idx, 1);
			state.selectedId = state.model.people[Math.max(0, idx - 1)]?.id || '';
			render(nodes, state);
			await saveAbout(nodes, state);
		});

	;[nodes.personName, nodes.personRole, nodes.personBio].filter(Boolean).forEach((el) => {
		el.addEventListener('input', () => {
			const person = getSelected(state.model, state.selectedId);
			syncSelectedFromForm(person, nodes);
		});
	});

	if (nodes.addSectionBtn)
		nodes.addSectionBtn.addEventListener('click', () => {
			const person = getSelected(state.model, state.selectedId);
			if (!person) return;
			if (!Array.isArray(person.sections)) person.sections = [];
			person.sections.push({ enabled: false, title: '', body: '' });
			renderSections(nodes, person);
		});

	if (nodes.addLinkBtn)
		nodes.addLinkBtn.addEventListener('click', () => {
			const person = getSelected(state.model, state.selectedId);
			if (!person) return;
			if (!Array.isArray(person.links)) person.links = [];
			person.links.push({ enabled: false, label: '', url: '' });
			renderLinks(nodes, person);
		});

	if (nodes.uploadPortraitBtn) {
		nodes.uploadPortraitBtn.addEventListener('click', (e) => {
			e?.preventDefault?.();
			if (nodes.portraitFile && typeof nodes.portraitFile.click === 'function') nodes.portraitFile.click();
		});
	}

	if (nodes.portraitFile)
		nodes.portraitFile.addEventListener('change', (e) => {
			const fileObj = e.target.files && e.target.files[0];
			if (!fileObj) return;

			try {
				handleSelectedPortraitFile(fileObj, state, nodes);
				setStatus(nodes.status, 'Portrait selected. It will upload when you save.');
				setTimeout(() => {
					if (nodes.status && nodes.status.textContent === 'Portrait selected. It will upload when you save.') {
						setStatus(nodes.status, '');
					}
				}, 1800);
			} finally {
				e.target.value = '';
			}
		});

	if (nodes.clearPortraitBtn)
		nodes.clearPortraitBtn.addEventListener('click', () => {
			const person = getSelected(state.model, state.selectedId);
			if (!person) return;
			const existing = String(person.portraitImageFile || '').trim();
			if (existing) state.portraitsToDelete.add(existing);
			clearPending(person);
			person.portraitImageFile = '';
			renderPortrait(nodes, person);
			renderSelect(nodes, state.model, state.selectedId);
		});

	if (nodes.saveBtn) nodes.saveBtn.addEventListener('click', () => saveAbout(nodes, state));

	loadAbout(nodes, state).catch(() => {});
}

if (document.readyState === 'loading') {
	document.addEventListener('DOMContentLoaded', init);
} else {
	init();
}
