import type { AdminPageListItem } from './types';

/** Every admin page, not just menu entries. @clause DES-ADM-4 */
export function allPageRows(pages: AdminPageListItem[]) {
	const sorted = [...pages].sort((a, b) => Number(b.path === '/') - Number(a.path === '/')
		|| (a.nav_order ?? Infinity) - (b.nav_order ?? Infinity)
		|| a.path.localeCompare(b.path) || a.id - b.id);
	const ids = new Set(sorted.map(page => page.id));
	const children = new Map<number, AdminPageListItem[]>();
	const roots: AdminPageListItem[] = [];
	for (const page of sorted) {
		const parent = page.nav_parent_id;
		if (page.path === '/' || parent == null || !ids.has(parent)) roots.push(page);
		else {
			const siblings = children.get(parent) ?? [];
			siblings.push(page);
			children.set(parent, siblings);
		}
	}

	const seen = new Set<AdminPageListItem>();
	const rows: { page: AdminPageListItem; depth: number }[] = [];
	// Visit genuine roots first; start a new branch for any unreachable cycle.
	for (const root of [...roots, ...sorted]) {
		if (seen.has(root)) continue;
		const stack = [{ page: root, depth: 0 }];
		while (stack.length) {
			const row = stack.pop()!;
			if (seen.has(row.page)) continue;
			seen.add(row.page);
			rows.push(row);
			const branch = children.get(row.page.id) ?? [];
			for (let i = branch.length - 1; i >= 0; i--) stack.push({ page: branch[i], depth: row.depth + 1 });
		}
	}
	return rows;
}
