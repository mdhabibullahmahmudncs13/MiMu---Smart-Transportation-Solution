# MiMu — Design System (v2.0)

> **Project:** MiMu – Smart Transportation Solution
> **Date:** November 2026
> **Version:** 2.0 (Marketplace Redesign)
> **Companion:** MiMu_PRD.md · MiMu_TRD.md

---

## Overview

MiMu adopts a generous, photography-and-card-led consumer marketplace aesthetic. The base canvas is **pure white** (`{colors.canvas}` — `#ffffff`) with deep near-black ink (`{colors.ink}` — `#222222`) for headlines and body, and a single voltage of **Rausch** (`{colors.primary}` — `#ff385c`) carrying every primary CTA, the search-button orb, the heart save state, and inline brand links. There is no secondary brand color in mainline surfaces — the **Luxe purple** (`{colors.luxe}` — `#460479`) and **Plus magenta** (`{colors.plus}` — `#92174d`) tokens are sub-brand accents scoped strictly to premium/specialty fleet tiers.

Type runs **Airbnb Cereal VF** with **Circular** and **Inter** as fallbacks, backed by the system stack. Display headlines stay at modest weights (22–28px in weight 500–700), letting visual showcase cards and clean spacing carry hierarchy rather than oversized typography.

The shape language is **soft**: buttons and text inputs use 8px radius (`{rounded.sm}`), property/fleet cards use 14px (`{rounded.md}`), category strips use 32px (`{rounded.xl}`), and the global search bar, search orb, heart buttons, and badges are fully pill/circular (`{rounded.full}`).

**Key Characteristics:**
- Single accent color: `{colors.primary}` (`#ff385c` — Rausch) carries primary CTAs, the search orb, save hearts, and brand wordmark. Most surfaces remain 90% white + ink.
- Modest display scale with **Inter** (open-source Cereal VF substitute) across web and mobile.
- Three-product centered top nav (`Rides`, `Rentals`, `Business`) with icons, `NEW` badges (`{component.new-tag}`), and an underline rule (`{component.product-tab-active}`).
- Pill-shaped global search bar (`{rounded.full}`) divided by 1px `#dddddd` hairlines into route/date/vehicle segments, terminated by a 48×48px circular Rausch search orb.
- Marketplace cards with 14px (`{rounded.md}`) corner clipping, floating top-left badge (`{component.guest-favorite-badge}`), top-right heart save toggle, and 4 lines of meta beneath.
- Single shadow tier (`rgba(0, 0, 0, 0.02) 0 0 0 1px, rgba(0, 0, 0, 0.04) 0 2px 6px 0, rgba(0, 0, 0, 0.1) 0 4px 8px 0`) used on hover-floated cards, the search bar, sticky reservation cards, and dropdowns.
- Light white footer (`{component.footer-light}`) + `{component.legal-band}` with clean 3-column text links and no dark contrast footer.

---

## Colors

### Brand & Accent
- **Rausch** (`{colors.primary}` — `#ff385c`): Single brand color for primary CTAs, search orb, heart save state, and inline brand links.
- **Rausch Active** (`{colors.primary-active}` — `#e00b41`): Press / pointer-down and active hover variant.
- **Rausch Disabled** (`{colors.primary-disabled}` — `#ffd1da`): Pale tint for disabled primary CTAs.
- **Luxe Purple** (`{colors.luxe}` — `#460479`): Scoped sub-brand accent for specialty/heavy-industrial tiers.
- **Plus Magenta** (`{colors.plus}` — `#92174d`): Scoped sub-brand accent for verified priority tiers.

### Surface
- **Canvas** (`{colors.canvas}` — `#ffffff`): Default page floor across all public and dashboard pages (light mode only).
- **Surface Soft** (`{colors.surface-soft}` — `#f7f7f7`): Subtle fill for disabled fields, nav hover states, and filter bands.
- **Surface Strong** (`{colors.surface-strong}` — `#f2f2f2`): Circular icon-button surface and secondary pill fills.

### Hairlines & Borders
- **Hairline** (`{colors.hairline}` — `#dddddd`): Default 1px border tone — search dividers, card borders, footer splitters, inputs.
- **Hairline Soft** (`{colors.hairline-soft}` — `#ebebeb`): Lighter divider for long-scrolling body separators.
- **Border Strong** (`{colors.border-strong}` — `#c1c1c1`): Heavier stroke on disabled outlines and resting form boundaries.

### Text
- **Ink** (`{colors.ink}` — `#222222`): Dominant text on light surfaces (never pure `#000000`).
- **Body** (`{colors.body}` — `#3f3f3f`): Secondary running copy.
- **Muted** (`{colors.muted}` — `#6a6a6a`): Subtitles, inactive tab labels, meta lines, "View all" links.
- **Muted Soft** (`{colors.muted-soft}` — `#929292`): Disabled link text (used sparingly).
- **Star Rating** (`{colors.star-rating}` — `#222222`): Star icons and rating numbers render in Ink, never yellow/gold.
- **On Primary** (`{colors.on-primary}` — `#ffffff`): White text on Rausch CTAs.

### Semantic
- **Error** (`{colors.primary-error-text}` — `#c13515`): Inline validation error text and destructive actions.
- **Error Hover** (`{colors.primary-error-text-hover}` — `#b32505`): Darker hover error state.
- **Legal Link Blue** (`{colors.legal-link}` — `#428bff`): Inline legal links inside `{component.legal-band}`.
- **Scrim** (`{colors.scrim}` — `#000000` at 50% opacity): Global modal backdrop.

---

## Typography

### Font Family
`"Airbnb Cereal VF", Circular, Inter, -apple-system, system-ui, Roboto, "Helvetica Neue", sans-serif` (with **Inter** loaded via `next/font/google` on web and system Inter/Roboto on mobile).

### Hierarchy

| Token | Size | Weight | Line Height | Letter Spacing | Use |
|---|---|---|---|---|---|
| `{typography.rating-display}` | 64px (`4rem`) | 700 | 1.1 | -1px | Rating / headline KPI display |
| `{typography.display-xl}` | 28px (`1.75rem`) | 700 | 1.43 | 0 | Homepage `h1` |
| `{typography.display-lg}` | 22px (`1.375rem`) | 500 | 1.18 | -0.44px | Detail page `h1` |
| `{typography.display-md}` | 21px (`1.3125rem`) | 700 | 1.43 | 0 | Section heads |
| `{typography.display-sm}` | 20px (`1.25rem`) | 600 | 1.20 | -0.18px | Sub-section titles |
| `{typography.title-md}` | 16px (`1rem`) | 600 | 1.25 | 0 | Card titles, city block titles |
| `{typography.title-sm}` | 16px (`1rem`) | 500 | 1.25 | 0 | Footer column heads |
| `{typography.body-md}` | 16px (`1rem`) | 400 | 1.5 | 0 | Running detail copy |
| `{typography.body-sm}` | 14px (`0.875rem`) | 400 | 1.43 | 0 | Card meta, dates, prices |
| `{typography.caption}` | 14px (`0.875rem`) | 500 | 1.29 | 0 | Search segment labels, form labels |
| `{typography.caption-sm}` | 13px (`0.8125rem`) | 400 | 1.23 | 0 | Footer legal line |
| `{typography.badge}` | 11px (`0.6875rem`) | 600 | 1.18 | 0 | Floating card badge |
| `{typography.micro-label}` | 12px (`0.75rem`) | 700 | 1.33 | 0 | Micro labels |
| `{typography.uppercase-tag}` | 8px (`0.5rem`) | 700 | 1.25 | 0.32px (uppercase) | "NEW" tag on nav tabs |
| `{typography.button-md}` | 16px (`1rem`) | 500 | 1.25 | 0 | Primary CTA labels |
| `{typography.button-sm}` | 14px (`0.875rem`) | 500 | 1.29 | 0 | Compact / pill button labels |
| `{typography.link}` | 14px (`0.875rem`) | 400 | 1.43 | 0 | Inline links |
| `{typography.nav-link}` | 16px (`1rem`) | 600 | 1.25 | 0 | Top product-nav labels |

---

## Layout & Elevation

- **Spacing System:** 4px base (`2px`, `4px`, `8px`, `12px`, `16px`, `24px`, `32px`, `48px`, `64px` major sections).
- **Containers:** `~1280px` max width on homepage and dashboards; `~1080px` on detail pages (64% left body + 32% sticky right `{component.reservation-card}`).
- **City / Hub Link Grid:** 6 columns on desktop (`>=1128px`), 2–3 on tablet (`744–1128px`), 1 on mobile (`<744px`).
- **Elevation:** Flat baseline (`95%` of surfaces) plus one shadow tier (`box-shadow: rgba(0, 0, 0, 0.02) 0 0 0 1px, rgba(0, 0, 0, 0.04) 0 2px 6px 0, rgba(0, 0, 0, 0.1) 0 4px 8px 0`) for hover-floated cards, search bar, dropdowns, and sticky reservation rails, plus `rgba(0, 0, 0, 0.5)` modal scrim.

---

## Components

- **`button-primary`** (`#ff385c`, white text, `8px` radius, `min-h-[48px]`, weight `500`), **`button-primary-active`** (`#e00b41`), **`button-primary-disabled`** (`#ffd1da`).
- **`button-secondary`** (white fill, `#222222` ink text, `1px solid #222222`, `8px` radius).
- **`button-tertiary-text`** (plain ink text, underlined on hover).
- **`button-pill-rausch`** (`#ff385c` pill, `9999px` radius, `14px` weight `500`).
- **`search-bar-pill`** (`9999px` radius, `min-h-[64px]`, `1px` `#dddddd` hairline + single shadow tier, divided segments, terminated by 48×48px Rausch **`search-orb`**).
- **`top-nav`** (`80px` min-height, `#ffffff` surface, `1px` `#dddddd` bottom hairline, centered product tabs with active `2px` ink underline and `NEW` pill tags).
- **`property-card`** (`14px` radius clipping, floating badge top-left, circular heart top-right, 4 lines meta beneath).
- **`rating-display-card`** (`64px/700` ink number flanked by SVG laurels), **`amenity-row`** (`12px` padding, `1px` `#ebebeb` outer dividers), **`host-card`** (`14px` radius, `24px` padding), **`reservation-card`** (sticky right rail, `14px` radius, `1px` hairline, single shadow tier, `24px` padding).
- **`text-input`** (`#ffffff`, `1px` `#dddddd` hairline, `8px` radius, `min-h-[56px]`, `2px` `#222222` border on focus without glow).
- **`footer-light`** (`#ffffff`, 3-column links with `24px` gutters) + **`legal-band`** (`13px` `#6a6a6a` muted text + `#428bff` legal links).
