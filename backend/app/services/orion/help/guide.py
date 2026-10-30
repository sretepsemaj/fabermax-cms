"""What Help knows about the admin: each screen, what it is for, and how to do common things.

Written by hand and kept short. When a screen or feature changes, change it
here too, so Help's answers match the product.
"""
from __future__ import annotations

# The screens Help may send someone to, by key. Page editors are reached by a page's path instead.
SCREENS: dict[str, tuple[str, str]] = {
    "home": ("/admin", "Admin home"),
    "site_profile": ("/admin/site-profile", "Site profile"),
    "site_settings": ("/admin/site", "Site settings"),
    "header": ("/admin/headerNav", "Header"),
    "pages": ("/admin/pages", "Pages"),
    "media": ("/admin/media", "Media"),
    "footer": ("/admin/footer", "Footer"),
    "publish": ("/admin/export", "Publish"),
    "sites": ("/admin/sites", "Your sites"),
}

GUIDE = """
FABERMAX ADMIN, SCREEN BY SCREEN

Admin home (/admin): the setup steps for a new site, in order, each with a button.

Site profile (/admin/site-profile): what the business is and does; it chooses the kind of site
(a maker's studio, a service business...) and its starting pages.

Site settings (/admin/site): the site's name and logo; its theme: colors, fonts, text size,
contrast (how much bigger headings are) and spacing; the style guide (how the site should look and
sound, which Orion follows); search defaults. A theme change reaches every page at once. In the
style card, Apply only previews: press Save to keep it.

Header (/admin/headerNav): how the header and menu look. Which pages are in the menu is set on Pages.

Pages (/admin/pages): every page of the site. Open one to edit it. The Menu card at the top of this
screen sets the menu, with buttons (there is no dragging): put pages under another
(Jewelry > Necklaces), move them up or down, rename them in the menu, hide them from it, and undo
a menu change.

A page (/admin/pages/<id>): the page editor. A page is a list of sections, top to bottom. Each
section is made from a template (hero, story, text, features, a collection's pieces, photos, quote,
testimonials, questions and answers, list of links, call to action, contact and visit, and the
maker's collections, featured piece, process and commissions) and has a few looks to choose from
(photo left or right, on a soft background...). Click a section to edit its words, photos and
links; Move up, Move down and Delete are on each section (Delete can be undone until the page is
saved). "Add a section" offers the templates that suit the page, grouped by what they do (opening,
showcase, story, proof, information, next step), then a look; it adds the section below the one
that is open. "Show all" lists every template and the older kinds of section (such as the contact
form). Links are chosen (a page of the site, a website, an email, a phone); a photo's description is
filled in from Media; a problem shows under its field, and Save lists what is left to fix.
Nothing is kept until Save.
Ask Orion, on the page editor, changes the page from plain words: "remove the get in touch band",
"put the press list higher", "use the calmer look for the story". The change shows unsaved, with
Undo; Save keeps it. Operators can also have Orion design a new section when no template fits.

Media (/admin/media): every photo. Pieces of work are photos in a collection (jewelry, pastels),
sorted into categories (necklaces, landscapes); each has a title, price (or Sold), description and
its own page. Upload photos here; set the description (alt text) so everyone can know what a photo
shows.

Footer (/admin/footer): the bottom of every page: contact details, links, social links.

Publish (/admin/export): builds the site and sends it to GitHub Pages; the site's own domain
(such as joycerobins.com) is connected here. Only published pages and photos go out.

Your sites (/admin/sites): switch between sites, for someone with more than one.

GOOD TO KNOW
- Draft pages stay in the admin; published ones go on the public site.
- Every page and photo change is kept only after Save.
- Orion never changes the site without showing the change first.
"""
