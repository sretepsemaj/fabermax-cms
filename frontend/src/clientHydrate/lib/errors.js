export function getErrorMessage(error, fallback = 'Request failed.') {
	const detail = error && typeof error === 'object' && 'detail' in error ? error.detail : undefined;

	if (detail && typeof detail === 'object' && 'detail' in detail && typeof detail.detail === 'string') {
		return detail.detail;
	}

	if (typeof detail === 'string') {
		return detail;
	}

	return fallback;
}