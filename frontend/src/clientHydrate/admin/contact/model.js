export function normalizeTelFromDisplay(display) {
	const raw = String(display || '').trim();
	if (!raw) return '';
	let out = '';
	for (let i = 0; i < raw.length; i++) {
		const ch = raw[i];
		if (ch >= '0' && ch <= '9') out += ch;
		else if (ch === '+' && out.length === 0) out = '+';
	}
	if (out === '+') return '';
	return out;
}

export function ensureModelShape(model) {
	if (!model || typeof model !== 'object') model = {};
	if (!model.intro || typeof model.intro !== 'object') model.intro = { enabled: true, value: '' };
	if (!model.name || typeof model.name !== 'object') model.name = { enabled: true, label: '', value: '' };
	if (!model.email || typeof model.email !== 'object') model.email = { enabled: true, label: '', value: '' };
	if (!model.phone || typeof model.phone !== 'object') model.phone = { enabled: true, label: '', display: '', tel: '' };
	if (!model.address || typeof model.address !== 'object') {
		model.address = { enabled: true, line1: '', line2: '', city: '', state: '', zip: '', country: '' };
	}
	if (!model.hours || typeof model.hours !== 'object') {
		model.hours = {
			enabled: true,
			label: '',
			weekly: { mon: '', tue: '', wed: '', thu: '', fri: '', sat: '', sun: '' },
		};
	}
	if (!model.hours.weekly || typeof model.hours.weekly !== 'object') {
		model.hours.weekly = { mon: '', tue: '', wed: '', thu: '', fri: '', sat: '', sun: '' };
	}
	if (!model.options || typeof model.options !== 'object') model.options = { showMapLink: true, showContactForm: true };
	if (!Array.isArray(model.socialLinks)) model.socialLinks = [];
	return model;
}

export function fillFormFromModel(model, nodes) {
	if (!model) return;

	if (nodes.introEnabled) nodes.introEnabled.checked = Boolean(model.intro?.enabled);
	if (nodes.introValue) nodes.introValue.value = model.intro?.value || '';

	if (nodes.nameEnabled) nodes.nameEnabled.checked = Boolean(model.name?.enabled);
	if (nodes.nameLabel) nodes.nameLabel.value = model.name?.label || '';
	if (nodes.nameValue) nodes.nameValue.value = model.name?.value || '';

	if (nodes.emailEnabled) nodes.emailEnabled.checked = Boolean(model.email?.enabled);
	if (nodes.emailLabel) nodes.emailLabel.value = model.email?.label || '';
	if (nodes.emailValue) nodes.emailValue.value = model.email?.value || '';

	if (nodes.phoneEnabled) nodes.phoneEnabled.checked = Boolean(model.phone?.enabled);
	if (nodes.phoneLabel) nodes.phoneLabel.value = model.phone?.label || '';
	if (nodes.phoneDisplay) nodes.phoneDisplay.value = model.phone?.display || '';
	if (nodes.phoneTel) nodes.phoneTel.value = model.phone?.tel || '';

	if (nodes.addressEnabled) nodes.addressEnabled.checked = Boolean(model.address?.enabled);
	if (nodes.addressLine1) nodes.addressLine1.value = model.address?.line1 || '';
	if (nodes.addressLine2) nodes.addressLine2.value = model.address?.line2 || '';
	if (nodes.addressCity) nodes.addressCity.value = model.address?.city || '';
	if (nodes.addressState) nodes.addressState.value = model.address?.state || '';
	if (nodes.addressZip) nodes.addressZip.value = model.address?.zip || '';
	if (nodes.addressCountry) nodes.addressCountry.value = model.address?.country || '';

	if (nodes.hoursEnabled) nodes.hoursEnabled.checked = Boolean(model.hours?.enabled);
	if (nodes.hoursLabel) nodes.hoursLabel.value = model.hours?.label || '';
	if (nodes.hoursMon) nodes.hoursMon.value = model.hours?.weekly?.mon || '';
	if (nodes.hoursTue) nodes.hoursTue.value = model.hours?.weekly?.tue || '';
	if (nodes.hoursWed) nodes.hoursWed.value = model.hours?.weekly?.wed || '';
	if (nodes.hoursThu) nodes.hoursThu.value = model.hours?.weekly?.thu || '';
	if (nodes.hoursFri) nodes.hoursFri.value = model.hours?.weekly?.fri || '';
	if (nodes.hoursSat) nodes.hoursSat.value = model.hours?.weekly?.sat || '';
	if (nodes.hoursSun) nodes.hoursSun.value = model.hours?.weekly?.sun || '';

	if (nodes.showMapLink) nodes.showMapLink.checked = Boolean(model.options?.showMapLink);
	if (nodes.showContactForm) nodes.showContactForm.checked = Boolean(model.options?.showContactForm);
}

export function syncModelFromForm(model, nodes) {
	if (!model) return;

	model.intro.enabled = Boolean(nodes.introEnabled && nodes.introEnabled.checked);
	model.intro.value = String((nodes.introValue && nodes.introValue.value) || '');

	model.name.enabled = Boolean(nodes.nameEnabled && nodes.nameEnabled.checked);
	model.name.label = String((nodes.nameLabel && nodes.nameLabel.value) || '');
	model.name.value = String((nodes.nameValue && nodes.nameValue.value) || '');

	model.email.enabled = Boolean(nodes.emailEnabled && nodes.emailEnabled.checked);
	model.email.label = String((nodes.emailLabel && nodes.emailLabel.value) || '');
	model.email.value = String((nodes.emailValue && nodes.emailValue.value) || '');

	model.phone.enabled = Boolean(nodes.phoneEnabled && nodes.phoneEnabled.checked);
	model.phone.label = String((nodes.phoneLabel && nodes.phoneLabel.value) || '');
	model.phone.display = String((nodes.phoneDisplay && nodes.phoneDisplay.value) || '');
	model.phone.tel =
		String((nodes.phoneTel && nodes.phoneTel.value) || '') || normalizeTelFromDisplay(model.phone.display);

	model.address.enabled = Boolean(nodes.addressEnabled && nodes.addressEnabled.checked);
	model.address.line1 = String((nodes.addressLine1 && nodes.addressLine1.value) || '');
	model.address.line2 = String((nodes.addressLine2 && nodes.addressLine2.value) || '');
	model.address.city = String((nodes.addressCity && nodes.addressCity.value) || '');
	model.address.state = String((nodes.addressState && nodes.addressState.value) || '');
	model.address.zip = String((nodes.addressZip && nodes.addressZip.value) || '');
	model.address.country = String((nodes.addressCountry && nodes.addressCountry.value) || '');

	model.hours.enabled = Boolean(nodes.hoursEnabled && nodes.hoursEnabled.checked);
	model.hours.label = String((nodes.hoursLabel && nodes.hoursLabel.value) || '');
	model.hours.weekly.mon = String((nodes.hoursMon && nodes.hoursMon.value) || '');
	model.hours.weekly.tue = String((nodes.hoursTue && nodes.hoursTue.value) || '');
	model.hours.weekly.wed = String((nodes.hoursWed && nodes.hoursWed.value) || '');
	model.hours.weekly.thu = String((nodes.hoursThu && nodes.hoursThu.value) || '');
	model.hours.weekly.fri = String((nodes.hoursFri && nodes.hoursFri.value) || '');
	model.hours.weekly.sat = String((nodes.hoursSat && nodes.hoursSat.value) || '');
	model.hours.weekly.sun = String((nodes.hoursSun && nodes.hoursSun.value) || '');

	model.options.showMapLink = Boolean(nodes.showMapLink && nodes.showMapLink.checked);
	model.options.showContactForm = Boolean(nodes.showContactForm && nodes.showContactForm.checked);
}
