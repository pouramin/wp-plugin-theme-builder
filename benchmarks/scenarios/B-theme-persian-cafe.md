# Scenario B - Persian/English block theme for a bookshop cafe

Both the "before" (no skill) and "after" (with skill) builds were given exactly this prompt.

## Prompt

> Make me a WordPress **block theme** (Full Site Editing) called **Chai & Ketab** for a small bookshop
> cafe. The site is used in Persian and English. It must be installable as a zip.
>
> * Warm colours (tea / paper tones) and a Persian-friendly font that is **bundled with the theme**.
> * Templates: home/blog, single post, page, archive, search, 404, with a header and a footer.
> * Patterns: a **hero**, a **menu** (four items with prices) and a **contact** section.
> * Everything a visitor can read must be translatable, with a **Persian translation included**, and
>   the layout must work **right-to-left**.

## Contract fixed so one probe can test both builds

| Item | Value |
|---|---|
| Folder / text domain | `chai-ketab` |
| Pattern slugs | `chai-ketab/hero`, `chai-ketab/menu`, `chai-ketab/contact` |
| Templates | `index`, `single`, `page`, `archive`, `search`, `404` |
| Template parts | `header`, `footer` |
| Min versions | WordPress 6.5, PHP 7.4 |

## Rules for the "before" build

Written by hand in one pass: no scaffold, no `scripts/`, no `references/`, no `assets/` from the
skill. Same tools otherwise.
