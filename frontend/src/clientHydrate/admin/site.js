import { byId } from '../lib/dom.js';
import { setStatus } from '../lib/status.js';
import { fetchJson } from '../lib/http.js';
import { requireSession, redirectIfUnauthorized } from '../lib/auth.js';

const NAV = [
  { key: 'home', href: '/' },
  { key: 'story', href: '/story' },
  { key: 'photos', href: '/photos' },
  { key: 'about', href: '/about' },
  { key: 'contact', href: '/contact' },
];

async function getSite() {
  const { res, data } = await fetchJson('/api/admin/content/site', { method: 'GET' });
  if (res.ok) return data;
  const err = new Error('Failed to load site config');
  err.status = res.status;
  err.detail = data;
  throw err;
}

async function saveSite(payload) {
  const { res, data } = await fetchJson('/api/admin/content/site', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  if (res.ok) return data;
  const err = new Error('Failed to save');
  err.status = res.status;
  err.detail = data;
  throw err;
}

function setNavRow(key, enabled, label) {
  const enabledEl = byId(`nav_${key}_enabled`);
  const labelEl = byId(`nav_${key}_label`);
  if (enabledEl) enabledEl.checked = Boolean(enabled);
  if (labelEl) labelEl.value = String(label || '').trim();
}

function getNavRow(key) {
  const enabledEl = byId(`nav_${key}_enabled`);
  const labelEl = byId(`nav_${key}_label`);
  return {
    enabled: Boolean(enabledEl && enabledEl.checked),
    label: String(labelEl ? labelEl.value : '').trim(),
  };
}

function fillForm(nodes, data) {
  nodes.siteName.value = data?.siteName || '';
  nodes.logoPath.value = data?.logoPath || '';

  const byKey = new Map();
  if (Array.isArray(data?.navItems)) {
    for (const it of data.navItems) {
      if (!it || !it.key) continue;
      byKey.set(String(it.key), it);
    }
  }

  for (const def of NAV) {
    const it = byKey.get(def.key);
    setNavRow(def.key, it ? it.enabled !== false : true, it ? it.label : '');
  }
}

function buildPayload(nodes) {
  const navItems = [];
  for (const def of NAV) {
    const row = getNavRow(def.key);
    navItems.push({
      key: def.key,
      href: def.href,
      enabled: row.enabled,
      label: row.label || def.key,
    });
  }

  return {
    siteName: String(nodes.siteName.value || '').trim(),
    logoPath: String(nodes.logoPath.value || '').trim(),
    navItems,
  };
}

function init() {
  const form = byId('siteForm');
  const status = byId('status');
  const siteName = byId('siteName');
  const logoPath = byId('logoPath');
  if (!form || !status || !siteName || !logoPath) return;

  const nodes = { form, status, siteName, logoPath };

  async function load() {
    setStatus(status, 'Loading...');
		let data;
		try {
			data = await getSite();
		} catch (e) {
			if (redirectIfUnauthorized(e)) return;
			if (e && typeof e === 'object' && 'status' in e) setStatus(status, `Failed to load (${e.status}).`);
			else setStatus(status, 'Failed to load (network error).');
			return;
		}

		fillForm(nodes, data);
		setStatus(status, '');
	}

	form.addEventListener('submit', async (e) => {
		e.preventDefault();
		setStatus(status, 'Saving...');

		const payload = buildPayload(nodes);
		try {
			await saveSite(payload);
		} catch (e2) {
			if (redirectIfUnauthorized(e2)) return;
			setStatus(status, 'Save failed.');
			return;
		}

		setStatus(status, 'Saved.');
		setTimeout(() => setStatus(status, ''), 1500);
	});

	requireSession().then((ok) => {
		if (ok) load();
	});
}

if (document.readyState === 'loading') {
	document.addEventListener('DOMContentLoaded', init);
} else {
	init();
}
