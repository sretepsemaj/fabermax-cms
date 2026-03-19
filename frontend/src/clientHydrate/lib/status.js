export function setStatus(node, message) {
	if (!node) return;
	node.textContent = String(message || '');
}