# SatsList HTML Tag Cheat Sheet

Practical meanings — not theory.

---

## Layout Containers

### `<div>`

Generic container.
Used for layout, spacing, grouping.

Think: "box".

---

### `<header>`

Top section of page or section.
Usually holds navigation.

---

### `<main>`

Main content area.
Usually one per page.

---

### `<section>`

Groups related content.
Often contains a heading.

Use when content has meaning.

---

### `<nav>`

Navigation links container.

Use for:

* main navbar
* menus
* major site navigation

---

## Text & Content

### `<h1>`

Main page title.
Usually once per page.

### `<h2>`, `<h3>`

Sub-headings.

### `<p>`

Paragraph text.

### `<span>`

Inline styling helper.
Does NOT create new block.

---

## Links & Actions

### `<a href="">`

Navigation link.

Use when:

* changing pages
* linking somewhere

---

### `<button>`

Action trigger.

Use when:

* submitting form
* opening menu (JS)
* doing an action

Rule:
Navigation → `<a>`
Action → `<button>`

---

## Lists

### `<ul>`

Unordered list container.

### `<li>`

List item.

---

## No-JS Dropdown (your mobile menu)

### `<details>`

Native browser dropdown.

* closed by default
* open/close handled by browser
* no JavaScript needed

Great for:

* mobile menus
* FAQs
* expandable filters

---

### `<summary>`

Clickable title of `<details>`.

Acts like a button.

Common styling:

* rounded background
* border
* cursor-pointer

---

## Forms (future use)

### `<form>`

Wraps inputs and submit logic.

### `<input>`

Single-line user input.

### `<textarea>`

Multi-line text.

### `<label>`

Label describing an input.

---

## Mental Model

Page = hierarchy:

header
nav
main
section
h1
p
div

Tags describe PURPOSE.
CSS/Tailwind describes LOOK.
