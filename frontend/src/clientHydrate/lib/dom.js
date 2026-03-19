export function byId(id) {
	return document.getElementById(id);
}

export function createEl(tag, attrs = {}, children = []) {
	const node = document.createElement(tag);

	for (const [key, value] of Object.entries(attrs)) {
		if (key === 'class') {
			node.className = value;
			continue;
		}

		if (key.startsWith('on') && typeof value === 'function') {
			node.addEventListener(key.slice(2), value);
			continue;
		}

		if (value === null || value === undefined || value === false) {
			continue;
		}

		node.setAttribute(key, value);
	}

	for (const child of children) {
		node.append(child);
	}

	return node;
}