# Theme Cheat Sheet

## Goal
Use short, consistent CSS variables (design tokens) so you can change the whole site theme by editing one place.

You’ll typically use them in markup like:

- `bg-[var(--bg)]`
- `text-[var(--txt)]`
- `border-[var(--bd)]`
- `bg-[var(--bt)] text-[var(--bt-txt)]`

## Core tokens (minimal set)
These are the ones you said you want to standardize on.

- `--bg`
  - Page background (applies to `html, body`)
- `--panel`
  - Surface/card/panel background (optional but very common)
- `--txt`
  - Primary text color
- `--txt2`
  - Secondary text color
- `--bd`
  - Default border/divider color
- `--bd2`
  - Default border/divider color
- `--btn`
  - Primary button background color
- `--btn-h`
  - Primary button background color on hover
- `--btn-txt`
  - Primary button text color
- `--btn-txt-h`
  - Primary button text color on hover

## Recommended “next” tokens (adds flexibility without getting messy)
Use these only when you need them.

### Links
- `--lnk`
  - Link color
- `--lnk-h`
  - Link hover color

### Buttons
- `--bt2`
  - Secondary button background
- `--bt2-txt`
  - Secondary button text
- `--bt-bd`
  - Button border

### Status colors
- `--ok`
  - Success/positive
- `--warn`
  - Warning
- `--err`
  - Error/destructive

### Focus / rings
- `--focus`
  - Focus ring color

## Optional: palette tokens (if you want a “color library” too)
If you like having named colors available for one-offs, keep a palette layer:

- `--c-white`, `--c-black`
- `--c-slate-50`, `--c-slate-300`, `--c-slate-700`, etc.
- `--c-red-500`, etc.

Then map your app tokens to palette tokens:

- `--txt: var(--c-slate-700)`
- `--txt2: var(--c-slate-300)`
- `--bt: var(--c-black)`

## Example :root block
```css
:root {
  /* palette (optional) */
  --c-white: #ffffff;
  --c-black: #000000;
  --c-slate-50: #f8fafc;
  --c-slate-300: #cbd5e1;
  --c-slate-700: #334155;

  /* core */
  --bg: var(--c-slate-50);
  --panel: var(--c-white);
  --txt: var(--c-slate-700);
  --txt2: var(--c-slate-300);
  --txt3: rgba(51, 65, 85, 0.55);
  --bd: rgba(51, 65, 85, 0.18);

  --bt: var(--c-black);
  --bt-txt: var(--c-white);

  /* links */
  --lnk: var(--bt);
  --lnk-h: #111827;

  /* status */
  --ok: #16a34a;
  --warn: #f59e0b;
  --err: #ef4444;

  --focus: #2563eb;
}
```

## Usage patterns (copy/paste)

### Page container / panel
- `class="bg-[var(--panel)] text-[var(--txt)] border border-[var(--bd)]"`

### Muted/secondary text
- `class="text-[var(--txt2)]"`

### Primary button
- `class="bg-[var(--bt)] text-[var(--bt-txt)]"`

### Links
- `a { color: var(--lnk); }`
- `a:hover { color: var(--lnk-h); }`

## Rules to keep it maintainable
- Don’t rename tokens that you’ve used in markup; change what they point to.
- Keep token values as valid CSS colors (hex/rgb/hsl/named colors).
- Add a new token only when you can explain why it’s different from existing ones.
