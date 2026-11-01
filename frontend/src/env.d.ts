/// <reference types="astro/client" />

declare namespace App {
	interface Locals {
		/** Set by the middleware: the viewer is logged in and works on this site. */
		siteMember?: boolean;
	}
}
