---
kind: readme
domain: none
status: current
---

# Site configuration

The admin settings loader shares its promise for a single request, so the page, editor and enclosing layout share the same site settings. Legacy and missing design values normalize to Picture First; the form ignores stale design input. Look (built-in or site colours and fonts) is still editable. The site cards offer the palette and supported fonts, explaining their effect with the site's own Look. Retired scale, shape, layout and component-colour settings are not form inputs. The authenticated save merges fonts and palette against the raw stored theme, not its default-filled read projection. See the [settings inventory](../../designs/designs.md#des-set-3).

On `/admin/site`, saved and staged settings populate the fields and palette preview. Initializing or redrawing the editor does not set theme variables on the document; the layout owns the fixed admin theme.

`core/storyPalette.ts` supplies the story card with the resolved palette (or existing theme defaults), scene background and optional `theme.story_words_colors`. These recent colours belong to this site's settings; they are separate from its seven-colour palette. The editor requests a keepalive PATCH via `admin/api.ts` so saving the page need not wait for a dot write.

| Entry | Purpose |
|---|---|
| `admin/` | Site editor, form parsing and request-local settings loader |
| `core/` | Identity, theme and palette contracts and normalization |
| `public/` | Public settings loader |
