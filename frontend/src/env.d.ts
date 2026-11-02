/// <reference types="astro/client" />

declare namespace App {
	interface Locals {
		/** Set by the middleware: the viewer is logged in and works on this site. */
		siteMember?: boolean;
		/** Set by the middleware for a visitor from a demo link: where every link on the page leads. */
		demoSignupUrl?: string;
	}
}
