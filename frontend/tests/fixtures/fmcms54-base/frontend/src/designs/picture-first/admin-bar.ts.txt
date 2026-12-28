const escape = (value: string): string => value.replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]!);

/** Portable markup only; the public adapter decides member eligibility.
 * @clause DES-SWT-3
 */
export function renderAdminBar(editHref: string): string {
  return `<div class="fm-admin-bar-room" aria-hidden="true"></div><nav class="fm-admin-bar" aria-label="Admin"><a class="fm-admin-bar__link" href="/admin"><span aria-hidden="true">←</span> Admin</a><span class="fm-admin-bar__line" aria-hidden="true"></span><a class="fm-admin-bar__link" href="${escape(editHref)}">Edit this page</a></nav><style>
.fm-admin-bar{position:fixed;inset-block-end:max(1rem, env(safe-area-inset-bottom));inset-inline-start:1rem;z-index:90;display:flex;align-items:center;gap:0.25rem;padding:0.25rem;border-radius:999px;background:#18181b;box-shadow:0 6px 24px rgb(0 0 0 / 0.25);font:500 0.9375rem/1.2 system-ui,-apple-system,'Segoe UI',sans-serif}
.fm-admin-bar .fm-admin-bar__link{display:inline-flex;align-items:center;gap:0.375rem;min-height:44px;padding:0 1rem;border-radius:999px;color:#fafafa;text-decoration:none}
.fm-admin-bar .fm-admin-bar__link:hover{background:#3f3f46}
.fm-admin-bar__link:focus-visible{outline:2px solid #fafafa;outline-offset:2px}
.fm-admin-bar__line{width:1px;height:1.25rem;background:#52525b}
.fm-admin-bar-room{height:5rem}
@media print{.fm-admin-bar,.fm-admin-bar-room{display:none}}
</style>`;
}
