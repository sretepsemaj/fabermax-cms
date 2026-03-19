import { byId } from '../lib/dom.js';
import { setStatus } from '../lib/status.js';
import { requireSession, redirectIfUnauthorized } from '../lib/auth.js';

import { getContact, saveContact } from './contact/api.js';
import { ensureModelShape, fillFormFromModel, syncModelFromForm } from './contact/model.js';
import { renderSocialLinks } from './contact/render.js';

function collectNodes() {
	return {
		introEnabled: byId('introEnabled'),
		introValue: byId('introValue'),

		nameEnabled: byId('nameEnabled'),
		nameLabel: byId('nameLabel'),
		nameValue: byId('nameValue'),

		emailEnabled: byId('emailEnabled'),
		emailLabel: byId('emailLabel'),
		emailValue: byId('emailValue'),

		phoneEnabled: byId('phoneEnabled'),
		phoneLabel: byId('phoneLabel'),
		phoneDisplay: byId('phoneDisplay'),
		phoneTel: byId('phoneTel'),

		addressEnabled: byId('addressEnabled'),
		addressLine1: byId('addressLine1'),
		addressLine2: byId('addressLine2'),
		addressCity: byId('addressCity'),
		addressState: byId('addressState'),
		addressZip: byId('addressZip'),
		addressCountry: byId('addressCountry'),

		hoursEnabled: byId('hoursEnabled'),
		hoursLabel: byId('hoursLabel'),
		hoursMon: byId('hoursMon'),
		hoursTue: byId('hoursTue'),
		hoursWed: byId('hoursWed'),
		hoursThu: byId('hoursThu'),
		hoursFri: byId('hoursFri'),
		hoursSat: byId('hoursSat'),
		hoursSun: byId('hoursSun'),

		socialList: byId('socialList'),
		addSocialBtn: byId('addSocialBtn'),

		showMapLink: byId('showMapLink'),
		showContactForm: byId('showContactForm'),

		saveBtn: byId('saveBtn'),
		status: byId('status'),
	};
}

function init() {
	const nodes = collectNodes();
	let model = null;

	function fillForm() {
		if (!model) return;
		fillFormFromModel(model, nodes);
		renderSocialLinks(nodes, model);
	}

	async function loadContact() {
		if (!(await requireSession())) return;
		try {
			const { res, data } = await getContact();
			if (res.ok) {
				model = ensureModelShape(data);
				fillForm();
				return;
			}

			if (redirectIfUnauthorized({ status: res.status })) return;
			setStatus(nodes.status, 'Failed to load.');
			return;
		} catch {
			setStatus(nodes.status, 'Failed to load.');
			return;
		}
	}

	async function saveContactClick() {
		if (!model) return;
		if (!(await requireSession())) return;
		syncModelFromForm(model, nodes);
		setStatus(nodes.status, 'Saving...');

		try {
			const { res } = await saveContact(model);
			if (!res.ok) {
				if (redirectIfUnauthorized({ status: res.status })) return;
				setStatus(nodes.status, 'Save failed.');
				return;
			}
		} catch {
			setStatus(nodes.status, 'Save failed.');
			return;
		}

		setStatus(nodes.status, 'Saved.');
		setTimeout(() => {
			setStatus(nodes.status, '');
		}, 1500);
	}

	if (nodes.addSocialBtn)
		nodes.addSocialBtn.addEventListener('click', () => {
			if (!model) return;
			if (!Array.isArray(model.socialLinks)) model.socialLinks = [];
			model.socialLinks.push({ enabled: true, platform: '', label: '', url: '' });
			renderSocialLinks(nodes, model);
		});

	if (nodes.saveBtn) nodes.saveBtn.addEventListener('click', () => saveContactClick());

	loadContact().catch(() => {});
}

if (document.readyState === 'loading') {
	document.addEventListener('DOMContentLoaded', init);
} else {
	init();
}
