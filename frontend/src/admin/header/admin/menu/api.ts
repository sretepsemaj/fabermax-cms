import { apiFetch } from '../../../../lib/api';
import type { BaseOptions } from '../../../../lib/types';

export type MenuItem = {
	page_id: number;
	label: string;
	path: string;
	template: string;
	published: boolean;
	children: MenuItem[];
};

export type AdminMenu = {
	items: MenuItem[];
	hidden: MenuItem[];
	can_undo: boolean;
	last_change: string | null;
};

export async function getAdminMenu(options: BaseOptions = {}): Promise<AdminMenu> {
	const data = await apiFetch<{ menu?: AdminMenu }>('/admin/v1/menu', {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});
	if (!data.menu) throw new Error('The menu was not returned.');
	return data.menu;
}

/** Run one menu change (group, ungroup, move, parent, visibility, rename, undo). */
export async function changeAdminMenu(route: string, body: Record<string, unknown>, options: BaseOptions = {}): Promise<AdminMenu> {
	const data = await apiFetch<{ menu?: AdminMenu }>(`/admin/v1/menu/${route}`, {
		method: 'POST',
		apiBaseUrl: options.apiBaseUrl,
		headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
		body: JSON.stringify(body),
	});
	if (!data.menu) throw new Error('The menu was not returned.');
	return data.menu;
}
