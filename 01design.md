# SatsList Design Cheat Sheet

Goal: simple, text-first marketplace (Craigslist philosophy).
Mobile = truth. Desktop = same layout with more space.

---

## Breakpoints (Tailwind defaults)

Tailwind is MOBILE-FIRST.

* `sm:` = 640px and up
* `md:` = 768px and up  ✅ nav switches here
* `lg:` = 1024px and up

Examples:

* `hidden md:flex`
  → hidden on mobile, flex on desktop
* `md:hidden`
  → visible on mobile, hidden desktop

---

## Typography (text sizes)

Approx pixel sizes:

* `text-xs` → 12px (tiny labels)
* `text-sm` → 14px (default UI text)
* `text-base` → 16px (larger mobile text)
* `text-lg` → 18px
* `text-xl` → 20px (headings)
* `text-2xl` → 24px (main title)

SatsList defaults:

* Body text: `text-sm`
* Headings: `text-xl sm:text-2xl`
* Dropdown items: `text-sm`

---

## Rounded Corners (Radius)

Common options:

* `rounded-none` → square edges (old-school/classified feel)
* `rounded-sm` → tiny rounding
* `rounded-md` → default button radius (balanced)
* `rounded-lg` → panels / dropdowns
* `rounded-xl` → homepage cards
* `rounded-full` → pill / circle buttons

Rule of thumb:

* Small UI = md
* Containers/panels = lg
* Feature cards = xl

---

## Colors (Dark Theme)

* Page bg: `bg-slate-950`
* Header bg: `bg-zinc-950`
* Button bg: `bg-zinc-900`
* Text default: `text-zinc-200`
* Hover text: `hover:text-white`
* Hover row: `hover:bg-zinc-900`
* Borders: `border-zinc-800`
* Dividers: `divide-zinc-700`

---

## Spacing (VERY IMPORTANT)

Tailwind scale:
1 unit = 0.25rem = 4px

### Padding

* `p-2` → 8px all sides
* `p-4` → 16px
* `px-4` → left & right padding
* `py-3` → top & bottom padding

### Margin

* `mt-2` → margin top 8px
* `mb-4` → margin bottom 16px
* `mx-auto` → center element horizontally
* `my-auto` → margin left 8px
* `mr-2` → margin right 8px

### Gap (flex/grid spacing)

* `gap-2` → 8px between items
* `gap-4` → 16px
* `gap-6` → 24px

---

## Width / Height

* `h-14` → 56px height (navbar)
* `w-48` → fixed width (192px)
* `w-max` → width = content size
* `min-w-[10rem]` → minimum width
* `max-w-4xl` → max container width

---

## Positioning (VERY COMMON)

### Position types

* `relative` → anchor for absolute children
* `absolute` → floats over layout
* `sticky` → sticks while scrolling
* `fixed` → stays fixed to screen

### Direction helpers

* `top-0` → top edge
* `bottom-0` → bottom edge
* `left-0` → align left
* `right-0` → align right
* `inset-0` → fill parent

Examples:

* `absolute right-0 mt-2`
  → dropdown aligned to right side

---

## Layout (Flex basics)

* `flex` → horizontal row
* `flex-col` → vertical column
* `items-center` → vertical centering
* `justify-between` → push left/right apart
* `justify-center` → center horizontally

---

## Overflow / Text control

* `overflow-hidden` → clip content
* `whitespace-nowrap` → prevent wrapping
* `truncate` → cut text with …
* `break-words` → wrap long words

---

## Borders / Dividers

* `border` → 1px border
* `border-b` → bottom only
* `divide-y` → lines between children (parent only!)

---

## Shadows

* `shadow-sm` → subtle
* `shadow-md` → balanced
* `shadow-lg` → floating panel (dropdowns)

---

## Navbar Decisions (Current)

Desktop nav:

* `hidden md:flex`

Mobile nav:

* `md:hidden`
* `<details><summary>` no JS

Dropdown:

* `w-max` = width fits longest item
* `divide-y` = clean separators
* `text-sm` menu items

---

## Mental Model (important)

You are NOT memorizing Tailwind.
You are combining:

SIZE + COLOR + LAYOUT + BEHAVIOR

Example:

`px-4 py-3 text-sm hover:bg-zinc-900`

means:
padding + text size + hover style.
