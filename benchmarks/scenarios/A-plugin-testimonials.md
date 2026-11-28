# Scenario A - Persian/English testimonials plugin

Both the "before" (no skill) and "after" (with skill) builds were given exactly this prompt.

## Prompt

> Make me a WordPress plugin called **FA Testimonials** for a site that is used in both Persian and
> English. It must be installable as a zip.
>
> * A **Testimonial** custom post type. Each testimonial has a customer name and a star rating from
>   1 to 5, edited in a meta box on the post screen.
> * A **settings page** under Settings: default layout (list or grid), show dates in the Jalali
>   (Shamsi) calendar yes/no, show Persian digits yes/no.
> * A **`[testimonials]` shortcode** with `count` and `min_rating` attributes that prints the
>   testimonials with their stars and date.
> * A public **REST endpoint** that returns the published testimonials as JSON.
> * Everything the admin or a visitor can read must be translatable, with a **Persian translation
>   included**, and the layout must work **right-to-left**.

## Contract fixed so one probe can test both builds

The prompt above is what an end user would say. To let the same automated probe exercise both
builds, the following identifiers were also given to both (they would normally be the author's
choice):

| Item | Value |
|---|---|
| Folder / text domain | `fa-testimonials` |
| Function / option prefix | `fatm` |
| Post type | `fatm_testimonial` |
| Post meta | `_fatm_customer` (string), `_fatm_rating` (int 1-5) |
| Option | `fatm_options` = `{ layout: list\|grid, jalali: 0\|1, fa_digits: 0\|1 }` |
| Shortcode | `[testimonials count="5" min_rating="1"]` |
| REST route | `GET /wp-json/fa-testimonials/v1/testimonials` (public) |
| Settings page slug | `fa-testimonials` |
| Min versions | WordPress 6.5, PHP 7.4 |

## Rules for the "before" build

Written by hand in one pass: no scaffold, no `scripts/`, no `references/`, no `assets/` from the
skill. Same tools otherwise (it may write any file).
