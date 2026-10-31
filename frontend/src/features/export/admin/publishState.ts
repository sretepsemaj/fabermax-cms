// What stands between the site and a publish, and what the last run did, in plain words.
import type { ExportRepoConnection, ExportRun } from './api';

type T = (key: string, fallback: string) => string;

const RUN_STATUS: Record<string, string> = {
	repo_shaped: 'Built, not published yet',
	published: 'Published',
	unchanged: 'Published (nothing had changed)',
	failed: 'Failed',
	preflight_failed: 'Stopped by the checks',
	blocked: 'Blocked',
};

export function runStatusLabel(status: string, t: T): string {
	return t(`admin.export.run_status.${status}`, RUN_STATUS[status] ?? status.replace(/_/g, ' '));
}

/** "Oct 30, 4:12 PM": when a run was made, in the server's time. */
export function runWhen(createdAt: string): string {
	const date = new Date(createdAt);
	return Number.isNaN(date.getTime())
		? createdAt
		: date.toLocaleString('en-US', { month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit' });
}

/** Each thing to do before Publish works, first one first; empty when it is ready. */
export function publishBlockers(latestRun: ExportRun | null, repo: ExportRepoConnection | null, t: T): string[] {
	const blockers: string[] = [];
	if (!latestRun?.output_path) blockers.push(t('admin.export.deploy.missing_build', 'Build the site first.'));
	else if (latestRun.status === 'published' || latestRun.status === 'unchanged') blockers.push(t('admin.export.deploy.already_published', 'This build is published. Build again to publish new changes.'));
	else if (latestRun.status !== 'repo_shaped') blockers.push(t('admin.export.deploy.missing_repo', 'The last build did not finish. Build again.'));
	if (!repo?.remote_url) blockers.push(t('admin.export.deploy.missing_remote', 'Connect your GitHub repository (in the GitHub card).'));
	else if (!repo.deploy_key?.configured) blockers.push(t('admin.export.deploy.missing_key', 'Create the deploy key (in the GitHub card).'));
	else if (!repo.ready_for_push) blockers.push(t('admin.export.deploy.not_ready', 'Add the deploy key in GitHub and test the connection (in the GitHub card).'));
	return blockers;
}
