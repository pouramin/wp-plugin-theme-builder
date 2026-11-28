=== FA Testimonials ===
Contributors: pouramin
Tags: testimonials, persian, rtl, jalali, reviews
Requires at least: 6.5
Tested up to: 6.9
Requires PHP: 7.4
Stable tag: 0.1.0
License: GPLv2 or later
License URI: https://www.gnu.org/licenses/gpl-2.0.html

Customer testimonials with star ratings, a list or grid shortcode, a REST endpoint and optional Jalali dates. English and Persian.

== Description ==

Customer testimonials with star ratings, a list or grid shortcode, a REST endpoint and optional Jalali dates. English and Persian.

Translation-ready. English is the source language; a Persian (fa_IR) translation ships in the languages folder and the plugin supports right-to-left layouts.

= Features =

* Testimonial custom post type with customer name and a 1-5 star rating.
* Settings page (Settings > Testimonials): list or grid layout, Jalali dates, Persian digits.
* `[testimonials count="5" min_rating="1"]` shortcode.
* Public REST endpoint: `/wp-json/fa-testimonials/v1/testimonials`.
* English source strings with a bundled Persian (fa_IR) translation; layouts use logical CSS so they work in RTL.

Jalali dates use PHP's intl extension. Without it the plugin shows Gregorian dates.

== Installation ==

1. Upload the plugin folder to `/wp-content/plugins/`, or install the zip from Plugins > Add New.
2. Activate the plugin from the Plugins screen.
3. Open Settings to configure it.

== Changelog ==

= 0.1.0 =
* Initial release.
