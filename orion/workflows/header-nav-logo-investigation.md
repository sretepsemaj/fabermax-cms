---
kind: reference
domain: none
status: current
---

# Header Nav Logo Investigation

Branch: `header-nav-logo-investigation`

This is an investigation-first pass. No Header Nav/media refactor was made, and no commit/push should happen from this pass.

Known example inspected:

```text
/media/media/images/webp/wendy-foster-creative-logo-horizontal-lg-b14f588c071c4835af626127ad65d324.webp
```

Local database evidence from `backend/data/app.db`:

```text
media.file_key   = wendy-foster-creative-logo-horizontal-lg-b14f588c071c4835af626127ad65d324
media.file_path  = /media/media/images/webp/wendy-foster-creative-logo-horizontal-lg-b14f588c071c4835af626127ad65d324.webp
media.thumb_path = /media/media/images/thumbs/wendy-foster-creative-logo-horizontal-lg-b14f588c071c4835af626127ad65d324.webp
media.media_role = site_logo
media.collection = branding
media.category   = logo
site_config.identity_json.logo_path = /media/media/images/webp/wendy-foster-creative-logo-horizontal-lg-b14f588c071c4835af626127ad65d324.webp
site_config.identity_json.logo_media_key = wendy-foster-creative-logo-horizontal-lg-b14f588c071c4835af626127ad65d324
site_config.identity_json.logo_thumb_path = /media/media/images/thumbs/wendy-foster-creative-logo-horizontal-lg-b14f588c071c4835af626127ad65d324.webp
```

Image dimensions on disk:

```text
full webp:  backend/data/media/media/images/webp/wendy-foster-creative-logo-horizontal-lg-b14f588c071c4835af626127ad65d324.webp  = 1024 x 392
thumb webp: backend/data/media/media/images/thumbs/wendy-foster-creative-logo-horizontal-lg-b14f588c071c4835af626127ad65d324.webp = 400 x 153
```

## 1. Exact media path ownership chain

### Backend config/static mount

Files:

```text
backend/app/core/config.py
backend/app/main.py
```

Relevant ownership:

```python
MEDIA_URL_PREFIX = _resolve_media_url_prefix()  # default: /media
MEDIA_DIR = DATA_DIR / "media"
app.mount(MEDIA_URL_PREFIX, StaticFiles(directory=str(MEDIA_DIR)), name="media")
```

Meaning:

- public URL prefix is `/media`
- filesystem root for that public prefix is `backend/data/media`
- a request to `/media/...` serves `backend/data/media/...`

### Backend media storage path

Files:

```text
backend/app/services/media/_storage.py
backend/app/services/media/images/uploads.py
```

`get_media_media_dirs("images")` creates this filesystem shape:

```python
media_root = get_media_root()                 # backend/data/media
media_root = ensure_dir(media_root / "media" / media_type)
webp_root = ensure_dir(media_root / "webp")
thumb_root = ensure_dir(media_root / "thumbs")
```

For image uploads that becomes:

```text
backend/data/media/media/images/webp/<file_key>.webp
backend/data/media/media/images/thumbs/<file_key>.webp
```

`process_upload_db()` then stores URL paths like this:

```python
file_path=f"{MEDIA_URL_PREFIX}/media/images/webp/{file_path.name}"
thumb_path=f"{MEDIA_URL_PREFIX}/media/images/thumbs/{thumb_path.name}"
```

With `MEDIA_URL_PREFIX = /media`, the stored public paths become:

```text
/media/media/images/webp/<file_key>.webp
/media/media/images/thumbs/<file_key>.webp
```

### Where `/media/media/...` is introduced

The duplication is introduced in backend media storage/upload code, not in Site Config or Header Nav:

```text
backend/app/services/media/_storage.py
  get_media_media_dirs() adds the inner "media" folder under MEDIA_DIR

backend/app/services/media/images/uploads.py
  process_upload_db() stores `{MEDIA_URL_PREFIX}/media/images/...`
```

The first `media` is the static URL mount prefix. The second `media` is the media library subfolder/namespace added by storage/upload code.

### Intentional, accidental, or legacy?

It is deliberate in the current code, but it reads like a legacy/accidental naming overlap rather than a clean public URL model.

Evidence:

- `MEDIA_DIR` already means the media root.
- `get_media_media_dirs()` then creates another `media/` subfolder inside that media root.
- frontend helpers such as `frontend/src/features/media/images/core/paths.ts` hardcode `IMAGE_MEDIA_PREFIX = '/media/media/images/'`, so the doubled shape has become a contract in existing frontend code.
- backend tests only require `file_path` and `thumb_path` to start with `/media/`; they do not require `/media/media/` specifically.

So the current shape is a real deployed/stored contract, but not a good logo-facing path shape.

## 2. Site Config branding/logo save path

Current `main` branch Site Config is still path-only:

```text
frontend/src/features/siteConfig/admin/components/SiteBrandingSection.astro
frontend/src/features/siteConfig/admin/forms/siteConfigForm.ts
frontend/src/pages/admin/action/site/save.ts
backend/app/schemas/site_config.py
backend/app/services/site_config/commands.py
backend/app/services/site_config/_serializers.py
```

Current main branch flow:

1. Branding card renders a text input named `logo_path`.
2. `parseSiteConfigForm()` reads `logo_path` from the form.
3. `/admin/action/site/save.ts` sends the whole Site Config payload to `/admin/v2/site-config`.
4. `update_site_config()` stores `payload.identity.model_dump()` into `site_config.identity_json`.
5. `serialize_site_config()` returns `identity.logo_path` as stored.

The local database currently also contains MVP bridge fields from the previous logo implementation pass:

```text
logo_media_key
logo_thumb_path
```

Those fields are data-level evidence of the intended media-backed bridge, but they are not part of current `main` code after this investigation branch was reset cleanly. On current `main`, public render still only consumes `logo_path`.

## 3. Header Nav public render path chain

Files:

```text
backend/app/services/site_config/_serializers.py
frontend/src/layouts/BaseLayout.astro
frontend/src/features/headerNav/public/components/HeaderNav.astro
frontend/src/features/headerNav/public/layouts/desktop/*.astro
frontend/src/features/headerNav/public/layouts/mobile/MobileHeaderNav.astro
```

Flow:

1. Backend public/admin layout composition loads Site Config.
2. Site Config serialization returns `identity.logo_path` as stored.
3. `BaseLayout.astro` passes that value to Header Nav:

```astro
<HeaderNav
  siteName={siteConfig.identity.site_name}
  siteNameFont={resolvedTheme.fonts.brand}
  logoPath={siteConfig.identity.logo_path ?? ''}
  navItems={navItems}
  headerNav={headerNavPreview}
/>
```

4. `HeaderNav.astro` normalizes the prop only as a non-empty string:

```ts
const resolvedLogoPath = asNonEmptyString(logoPath);
```

5. The selected Header Nav layout renders the image with:

```astro
<img data-site-brand-logo src={resolvedLogoPath} ... style={logoStyle} />
```

Header Nav does not resolve paths, does not query media, and does not choose between full vs thumb. It uses whatever `BaseLayout` passes as `logoPath`.

## 4. Full webp vs thumbnail answer

For the known example, public Header Nav is using the full webp path, not the thumbnail.

Evidence:

- `site_config.identity_json.logo_path` is the full path:

```text
/media/media/images/webp/wendy-foster-creative-logo-horizontal-lg-b14f588c071c4835af626127ad65d324.webp
```

- `site_config.identity_json.logo_thumb_path` exists in local data, but `BaseLayout.astro` does not read/pass it.
- `HeaderNav.astro` only accepts one `logoPath` prop and forwards that to `<img src>`, so it cannot choose a thumb unless `logoPath` was already the thumb.
- The thumb path is:

```text
/media/media/images/thumbs/wendy-foster-creative-logo-horizontal-lg-b14f588c071c4835af626127ad65d324.webp
```

and that is not the value currently passed to Header Nav.

Conclusion: the small display is not caused by using the thumbnail. It is using the full 1024x392 webp and shrinking it via Header Nav CSS/layout constraints.

## 5. Exact logo size/render ownership chain

### Header Nav setting

Local database evidence:

```text
header_nav.header_height = xtall
header_nav.brand_max_logo_height = md
header_nav.show_site_name_with_logo = 0
header_nav.layout_preset = logo-site-inline-split
```

So the header itself is tall (`xtall`), but the logo size setting remains `md`.

### CSS style derivation

Files:

```text
frontend/src/features/headerNav/public/styles.ts
frontend/src/features/headerNav/core/defaults.ts
frontend/src/features/headerNav/core/presets.ts
```

`styles.ts` derives logo style:

```ts
const logoHeight = headerNavLogoHeightToCssValue(settings?.brand_max_logo_height);

logoStyle: {
  'max-height': logoHeight,
  height: 'auto',
  width: 'auto',
}
```

`presets.ts` resolves invalid/missing values to the `md` logo height:

```ts
export function headerNavLogoHeightToCssValue(preset: unknown): string {
  return lookupDefault(HEADER_NAV_LOGO_HEIGHTS, preset, HEADER_NAV_LOGO_HEIGHTS.md);
}
```

`defaults.ts` defines the actual logo height scale:

```ts
HEADER_NAV_LOGO_HEIGHTS = {
  sm: '28px',
  md: '36px',
  lg: '48px',
}
```

Current configured value is `md`, so `logoStyle` becomes approximately:

```css
max-height: 36px;
height: auto;
width: auto;
```

For the known 1024x392 horizontal logo, a 36px displayed height yields roughly:

```text
display width = 1024 / 392 * 36 = ~94px
```

That is why the logo appears small even in an `xtall` header.

### Layout constraints

Primary current layout from local data:

```text
frontend/src/features/headerNav/public/layouts/desktop/LogoSiteInlineSplitLayout.astro
```

It renders:

```astro
<img
  data-site-brand-logo
  src={resolvedLogoPath}
  class="block h-auto w-auto max-w-full shrink-0"
  style={logoStyle}
/>
```

The relevant size owner is still the inline `style={logoStyle}` from `styles.ts`. The layout's `h-auto w-auto max-w-full shrink-0` does not enlarge the image beyond that max-height.

Other layouts also pass the same `logoStyle` to their `<img>` elements, often with `h-full w-auto object-contain`; the shared `max-height` still caps the display.

Mobile layout has an additional fixed logo lane:

```text
frontend/src/features/headerNav/public/layouts/mobile/MobileHeaderNav.astro
class="min-w-0 grid grid-cols-[6rem_minmax(0,1fr)] ..."
```

but the known issue is not primarily a mobile thumbnail issue; the shared logo max-height remains the decisive cap.

## 6. Exact file that makes the logo too small

Primary file:

```text
frontend/src/features/headerNav/public/styles.ts
```

because it sets the actual rendered image style:

```ts
logoStyle: {
  'max-height': logoHeight,
  height: 'auto',
  width: 'auto',
}
```

Supporting scale/default files:

```text
frontend/src/features/headerNav/core/defaults.ts
frontend/src/features/headerNav/core/presets.ts
```

because they define and resolve `md` to `36px`, with `lg` capped at `48px`.

Data-level contributor:

```text
header_nav.brand_max_logo_height = md
```

because this chooses the 36px value despite an `xtall` 104px header.

## 7. Minimal fix proposal: logo sizing

Smallest safe fix path:

1. Keep Header Nav layouts unchanged.
2. Keep Header Nav public ownership unchanged.
3. Expand the shared logo height scale or adjust the selected logo size default, instead of patching each layout.
4. Prefer a controlled Header Nav setting change over per-layout CSS hacks.

Recommended minimal code pass:

```text
frontend/src/features/headerNav/core/defaults.ts
frontend/src/features/headerNav/core/presets.ts if needed
frontend/src/features/headerNav/admin/forms/headerNavFields.ts if adding labels/options
```

Options, ordered by safety:

### Option A: data-only/admin setting change

If this is only one site/config instance, set `brand_max_logo_height` to `lg` in admin. This moves from 36px to 48px and gives the known logo roughly 125px width.

Pros:

- no code change
- no responsive/layout risk

Cons:

- `lg = 48px` may still be too small for wide horizontal logos in a 104px header

### Option B: add an `xl` logo size token

Add a new logo size value such as:

```ts
xl: '64px'
```

Then expose/select it in the admin Header Nav logo size options.

For the known logo, 64px height yields roughly 167px width.

Pros:

- shared fix at the correct layer
- no layout redesign
- preserves existing `sm/md/lg` behavior
- explicit admin control

Cons:

- persisted enum/field options must accept/display the new value consistently

### Option C: make `xtall` header default to larger logo when unset

This is less preferred because it couples header height and logo height implicitly. The current model intentionally has separate controls.

Recommendation: use Option B for a coding pass if `lg` is not enough.

## 8. Minimal fix proposal: cleaner logo asset path handling

Do not try to globally rename the whole media library path in the same pass as logo sizing.

The doubled `/media/media/...` shape is currently a stored/public contract used by:

```text
backend/app/services/media/images/uploads.py
frontend/src/features/media/images/core/paths.ts
existing Media rows and site_config.logo_path values
existing files under backend/data/media/media/images/...
```

Changing it globally would need redirects or migration.

Smallest safe logo-specific path cleanup path:

1. Keep existing `/media/media/images/...` working forever for old/general media.
2. For new `site_logo` uploads only, write a logo-specific storage URL shape, for example:

```text
/media/logo/webp/<file_key>.webp
/media/logo/thumbs/<file_key>.webp
```

3. Keep filesystem under the existing static root:

```text
backend/data/media/logo/webp/<file_key>.webp
backend/data/media/logo/thumbs/<file_key>.webp
```

4. Teach media delete/path resolution to handle both old and new paths through the existing `media_url_to_path()` pattern, which already maps any `/media/...` path under `MEDIA_DIR` safely.
5. Do not migrate existing logo rows in the same pass unless there is a separate compatibility/migration step.
6. Site Config should continue to store identity (`logo_media_key`) and serialize a renderable `logo_path`; Header Nav should not learn path rules.

Files likely touched in a future path cleanup pass:

```text
backend/app/services/media/_storage.py
backend/app/services/media/images/uploads.py
backend/app/services/media/_serializers.py only if exposing derived/role-specific paths
frontend/src/features/media/images/core/paths.ts only if preview helpers need to normalize bare logo paths
frontend/src/features/siteConfig/* only if Branding upload/select should prefer logo paths explicitly
```

Alternative global cleanup:

- Change all media images from `/media/media/images/...` to `/media/images/...`.
- This is cleaner conceptually, but not MVP-safe because it affects existing media rows, frontend helper constants, tests, and stored public URLs.

Recommendation: separate path cleanup from Header Nav sizing. Start with logo-specific role-aware paths for new `site_logo` uploads, while preserving old paths.

## 9. Recommended implementation split

### Pass 1: Header Nav logo display size only

Goal: make the public logo visually correct without touching media storage.

Recommended change:

- add/select a larger shared logo size option (`xl`) or update the specific config to `lg` if acceptable
- verify Header Nav still uses full `logo_path`
- no media path migration

### Pass 2: Logo-specific media path cleanup

Goal: cleaner future logo URLs without breaking existing media.

Recommended change:

- add role-aware `site_logo` storage path for new uploads
- store new logo full/thumb paths under `/media/logo/...`
- leave existing `/media/media/images/...` rows valid
- do not change Header Nav ownership; keep it consuming resolved `logoPath`

### Pass 3: Optional migration/aliasing

Only if needed:

- migrate existing `site_logo` assets from old path to new path
- update `Media.file_path`, `Media.thumb_path`, and Site Config references
- or add static/route aliases so old paths continue working

## 10. Investigation-only notes

No code experiment was required. The investigation used:

- source inspection
- local SQLite inspection of `media`, `site_config`, and `header_nav`
- local image dimension inspection with Pillow

A previous uncommitted implementation from `site-config-logo-audit` was present in the worktree when switching branches. It was stashed before this investigation doc was written so this branch could remain a clean investigation branch from `main`.
