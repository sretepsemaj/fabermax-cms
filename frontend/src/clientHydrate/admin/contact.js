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

async function getContact() {
	return await apiJson('/api/content/contact', { method: 'GET' });
}

async function saveContact(model) {
	return await apiJson('/api/content/contact', {
		method: 'POST',
		headers: { 'Content-Type': 'application/json' },
		body: JSON.stringify(model),
	});
}

function el(tag, attrs = {}, children = []) {
	const node = document.createElement(tag);
	for (const [k, v] of Object.entries(attrs)) {
		if (k === 'class') node.className = v;
		else if (k.startsWith('on') && typeof v === 'function') node.addEventListener(k.slice(2), v);
		else if (k === 'checked') node.checked = Boolean(v);
		else node.setAttribute(k, v);
	}
	for (const child of children) node.append(child);
	return node;
}

function normalizeTelFromDisplay(display) {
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

function init() {
	const introEnabled = qs('introEnabled');
	const introValue = qs('introValue');

	const nameEnabled = qs('nameEnabled');
	const nameLabel = qs('nameLabel');
	const nameValue = qs('nameValue');

	const emailEnabled = qs('emailEnabled');
	const emailLabel = qs('emailLabel');
	const emailValue = qs('emailValue');

	const phoneEnabled = qs('phoneEnabled');
	const phoneLabel = qs('phoneLabel');
	const phoneDisplay = qs('phoneDisplay');
	const phoneTel = qs('phoneTel');

	const addressEnabled = qs('addressEnabled');
	const addressLine1 = qs('addressLine1');
	const addressLine2 = qs('addressLine2');
	const addressCity = qs('addressCity');
	const addressState = qs('addressState');
	const addressZip = qs('addressZip');
	const addressCountry = qs('addressCountry');

	const hoursEnabled = qs('hoursEnabled');
	const hoursLabel = qs('hoursLabel');
	const hoursMon = qs('hoursMon');
	const hoursTue = qs('hoursTue');
	const hoursWed = qs('hoursWed');
	const hoursThu = qs('hoursThu');
	const hoursFri = qs('hoursFri');
	const hoursSat = qs('hoursSat');
	const hoursSun = qs('hoursSun');

	const socialList = qs('socialList');
	const addSocialBtn = qs('addSocialBtn');

	const showMapLink = qs('showMapLink');
	const showContactForm = qs('showContactForm');

	const saveBtn = qs('saveBtn');
	const status = qs('status');

	let model = null;

	function renderSocialLinks() {
		if (!socialList) return;
		socialList.innerHTML = '';

		const links = Array.isArray(model?.socialLinks) ? model.socialLinks : [];
		if (links.length === 0) {
			socialList.append(el('div', { class: 'text-sm text-gray-600' }, ['No social links. Click “Add link”.']));
			return;
		}

		links.forEach((link, idx) => {
			const row = el('div', { class: 'grid grid-cols-1 gap-2 rounded border p-3 sm:grid-cols-5 sm:items-end' });

			const enabledWrap = el('label', { class: 'flex items-center gap-2 text-sm sm:col-span-1' }, [
				el('input', { type: 'checkbox' }),
				el('span', {}, ['Enabled']),
			]);
			enabledWrap.querySelector('input').checked = Boolean(link.enabled);
			enabledWrap.querySelector('input').addEventListener('change', (e) => {
				link.enabled = e.target.checked;
			});

			const platform = el('div', { class: 'sm:col-span-1' }, [
				el('label', { class: 'block text-sm font-medium' }, ['Platform']),
				el('input', { class: 'mt-1 block w-full rounded border p-2 text-sm', type: 'text', value: link.platform || '' }),
			]);
			platform.querySelector('input').addEventListener('input', (e) => (link.platform = e.target.value));

			const label = el('div', { class: 'sm:col-span-1' }, [
				el('label', { class: 'block text-sm font-medium' }, ['Label']),
				el('input', { class: 'mt-1 block w-full rounded border p-2 text-sm', type: 'text', value: link.label || '' }),
			]);
			label.querySelector('input').addEventListener('input', (e) => (link.label = e.target.value));

			const url = el('div', { class: 'sm:col-span-2' }, [
				el('label', { class: 'block text-sm font-medium' }, ['URL']),
				el('input', {
					class: 'mt-1 block w-full rounded border p-2 text-sm',
					type: 'url',
					placeholder: 'https://...',
					value: link.url || '',
				}),
			]);
			url.querySelector('input').addEventListener('input', (e) => (link.url = e.target.value));

			const removeBtn = el(
				'button',
				{ class: 'text-sm underline justify-self-start sm:col-span-5', type: 'button' },
				['Remove']
			);
			removeBtn.addEventListener('click', () => {
				links.splice(idx, 1);
				renderSocialLinks();
			});

			row.append(enabledWrap, platform, label, url, removeBtn);
			socialList.append(row);
		});
	}

	function fillForm() {
		if (!model) return;

		if (introEnabled) introEnabled.checked = Boolean(model.intro?.enabled);
		if (introValue) introValue.value = model.intro?.value || '';

		if (nameEnabled) nameEnabled.checked = Boolean(model.name?.enabled);
		if (nameLabel) nameLabel.value = model.name?.label || '';
		if (nameValue) nameValue.value = model.name?.value || '';

		if (emailEnabled) emailEnabled.checked = Boolean(model.email?.enabled);
		if (emailLabel) emailLabel.value = model.email?.label || '';
		if (emailValue) emailValue.value = model.email?.value || '';

		if (phoneEnabled) phoneEnabled.checked = Boolean(model.phone?.enabled);
		if (phoneLabel) phoneLabel.value = model.phone?.label || '';
		if (phoneDisplay) phoneDisplay.value = model.phone?.display || '';
		if (phoneTel) phoneTel.value = model.phone?.tel || '';

		if (addressEnabled) addressEnabled.checked = Boolean(model.address?.enabled);
		if (addressLine1) addressLine1.value = model.address?.line1 || '';
		if (addressLine2) addressLine2.value = model.address?.line2 || '';
		if (addressCity) addressCity.value = model.address?.city || '';
		if (addressState) addressState.value = model.address?.state || '';
		if (addressZip) addressZip.value = model.address?.zip || '';
		if (addressCountry) addressCountry.value = model.address?.country || '';

		if (hoursEnabled) hoursEnabled.checked = Boolean(model.hours?.enabled);
		if (hoursLabel) hoursLabel.value = model.hours?.label || '';
		if (hoursMon) hoursMon.value = model.hours?.weekly?.mon || '';
		if (hoursTue) hoursTue.value = model.hours?.weekly?.tue || '';
		if (hoursWed) hoursWed.value = model.hours?.weekly?.wed || '';
		if (hoursThu) hoursThu.value = model.hours?.weekly?.thu || '';
		if (hoursFri) hoursFri.value = model.hours?.weekly?.fri || '';
		if (hoursSat) hoursSat.value = model.hours?.weekly?.sat || '';
		if (hoursSun) hoursSun.value = model.hours?.weekly?.sun || '';

		if (showMapLink) showMapLink.checked = Boolean(model.options?.showMapLink);
		if (showContactForm) showContactForm.checked = Boolean(model.options?.showContactForm);

		renderSocialLinks();
	}

	function syncModelFromForm() {
		if (!model) return;

		model.intro.enabled = Boolean(introEnabled && introEnabled.checked);
		model.intro.value = String((introValue && introValue.value) || '');

		model.name.enabled = Boolean(nameEnabled && nameEnabled.checked);
		model.name.label = String((nameLabel && nameLabel.value) || '');
		model.name.value = String((nameValue && nameValue.value) || '');

		model.email.enabled = Boolean(emailEnabled && emailEnabled.checked);
		model.email.label = String((emailLabel && emailLabel.value) || '');
		model.email.value = String((emailValue && emailValue.value) || '');

		model.phone.enabled = Boolean(phoneEnabled && phoneEnabled.checked);
		model.phone.label = String((phoneLabel && phoneLabel.value) || '');
		model.phone.display = String((phoneDisplay && phoneDisplay.value) || '');
		model.phone.tel =
			String((phoneTel && phoneTel.value) || '') || normalizeTelFromDisplay(model.phone.display);

		model.address.enabled = Boolean(addressEnabled && addressEnabled.checked);
		model.address.line1 = String((addressLine1 && addressLine1.value) || '');
		model.address.line2 = String((addressLine2 && addressLine2.value) || '');
		model.address.city = String((addressCity && addressCity.value) || '');
		model.address.state = String((addressState && addressState.value) || '');
		model.address.zip = String((addressZip && addressZip.value) || '');
		model.address.country = String((addressCountry && addressCountry.value) || '');

		model.hours.enabled = Boolean(hoursEnabled && hoursEnabled.checked);
		model.hours.label = String((hoursLabel && hoursLabel.value) || '');
		model.hours.weekly.mon = String((hoursMon && hoursMon.value) || '');
		model.hours.weekly.tue = String((hoursTue && hoursTue.value) || '');
		model.hours.weekly.wed = String((hoursWed && hoursWed.value) || '');
		model.hours.weekly.thu = String((hoursThu && hoursThu.value) || '');
		model.hours.weekly.fri = String((hoursFri && hoursFri.value) || '');
		model.hours.weekly.sat = String((hoursSat && hoursSat.value) || '');
		model.hours.weekly.sun = String((hoursSun && hoursSun.value) || '');

		model.options.showMapLink = Boolean(showMapLink && showMapLink.checked);
		model.options.showContactForm = Boolean(showContactForm && showContactForm.checked);
	}

	async function loadContact() {
		if (!(await requireSession())) return;
		let data;
		try {
			({ res: null, data } = await getContact());
		} catch {
			if (status) status.textContent = 'Failed to load.';
			return;
		}
		model = data;
		fillForm();
	}

	async function saveContactClick() {
		if (!model) return;
		if (!(await requireSession())) return;
		syncModelFromForm();
		if (status) status.textContent = 'Saving...';

		let resp;
		try {
			resp = await saveContact(model);
		} catch {
			resp = null;
		}

		if (!resp || !resp.res || !resp.res.ok) {
			if (resp && resp.res && resp.res.status === 401) {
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

	if (addSocialBtn)
		addSocialBtn.addEventListener('click', () => {
			if (!model) return;
			if (!Array.isArray(model.socialLinks)) model.socialLinks = [];
			model.socialLinks.push({ enabled: true, platform: '', label: '', url: '' });
			renderSocialLinks();
		});

	if (saveBtn) saveBtn.addEventListener('click', () => saveContactClick());

	loadContact().catch(() => {});
}

if (document.readyState === 'loading') {
	document.addEventListener('DOMContentLoaded', init);
} else {
	init();
}
