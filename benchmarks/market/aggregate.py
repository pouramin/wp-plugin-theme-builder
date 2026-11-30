#!/usr/bin/env python3
"""aggregate.py - tables for docs/MARKET-STUDY.md from summary.json (no arithmetic by hand)."""
import json
import os
import statistics as st

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, "summary.json"), encoding="utf-8"))
rows = D["rows"]
wp = [r for r in rows if r["kind"] == "theme" and r["wp"]]                 # real WordPress theme front ends
fa = [r for r in wp if r["dir"] == "rtl"]                                  # Persian / RTL WordPress themes
n = lambda xs: sum(1 for _ in xs)
med = lambda xs: st.median(xs) if xs else None

out = {
    "sample": {"demos": len(rows), "wp_theme_front_ends": len(wp), "persian_rtl_wp_themes": len(fa),
               "not_wordpress_front_ends": [(r["id"], r["builder"]) for r in rows if not r["wp"]]},
    "architecture_wp_themes": {
        "block_theme": n(r for r in wp if r["block_theme"]),
        "elementor": n(r for r in wp if r["builder"] == "elementor"),
        "wpbakery": n(r for r in wp if r["builder"] == "wpbakery"),
        "woocommerce": n(r for r in wp if r["woo"]),
        "child_theme_seen": n(r for r in wp if r["child"]),
        "companion_plugin_seen": n(r for r in wp if r["companion_plugin"]),
        "plugins_enqueued_median": med([r["plugins"] for r in wp]),
        "plugins_enqueued_max": max(r["plugins"] for r in wp),
    },
    "rtl_persian_wp_themes": {
        "dir_rtl_and_body_rtl": n(r for r in fa if r["dir"] == "rtl"),
        "rtl_stylesheet_files_all_css_median": med([r["rtl_files"] for r in fa]),
        "theme_own_css": {
            "theme_ships_an_rtl_stylesheet": n(r for r in fa if r["theme_rtl_files"] > 0),
            "theme_rtl_files_median": med([r["theme_rtl_files"] for r in fa]), "theme_rtl_files_max": max(r["theme_rtl_files"] for r in fa),
            "more_physical_than_logical": n(r for r in fa if r["theme_phys"] > r["theme_logi"]),
            "more_logical_than_physical": n(r for r in fa if r["theme_logi"] > r["theme_phys"]),
            "zero_logical_declarations": n(r for r in fa if r["theme_logi"] == 0),
        },
        "all_loaded_css_incl_third_party": {
            "more_physical_than_logical": n(r for r in fa if r["phys"] > r["logi"]),
            "zero_logical_declarations": n(r for r in fa if r["logi"] == 0),
        },
        "html_lang_missing_or_not_bcp47": n(r for r in fa if r["lang"] in (None,) or (r["lang"] and "_" in r["lang"])),
    },
    "fonts_persian_wp_themes": {
        "self_hosted_persian_font_not_vazirmatn": n(r for r in fa if r["font"] == "local-persian"),
        "vazirmatn": n(r for r in fa if r["font"] == "vazirmatn"),
        "persian_digits_font_build_in_use": n(r for r in fa if r["fanum"]),
        "google_fonts_used": n(r for r in fa if r["google_fonts"]),
        "any_third_party_host": n(r for r in fa if r["third_party"] > 0),
    },
    "vazirmatn_anywhere": n(r for r in rows if r["font"] == "vazirmatn"),
    "persian_content": {"jalali_month_names_in_visible_text": n(r for r in fa if r["jalali_names"] > 0)},
    "weight_wp_themes": {
        "requests_median": med([r["req"] for r in wp]), "requests_min": min(r["req"] for r in wp), "requests_max": max(r["req"] for r in wp),
        "transfer_kb_median_where_visible": med([r["kb"] for r in wp if r["kb"] > 0]),
        "dom_nodes_median": med([r["dom"] for r in wp]), "dom_nodes_max": max(r["dom"] for r in wp),
    },
    "libraries_wp_themes": {"jquery": n(r for r in wp if r["jquery"]), "swiper": n(r for r in wp if r["swiper"])},
    "quality_signals_wp_themes": {
        "no_h1_on_home": n(r for r in wp if r["h1"] == 0), "no_main_landmark": n(r for r in wp if not r["main"]),
        "skip_link": n(r for r in wp if r["skip_link"]),
    },
    "envato_declared": D["envato_declared_compatibility_in_titles"],
}
print(json.dumps(out, indent=2, ensure_ascii=False))
with open(os.path.join(HERE, "aggregate.json"), "w", encoding="utf-8", newline="\n") as fh:
    json.dump(out, fh, indent=2, ensure_ascii=False)
