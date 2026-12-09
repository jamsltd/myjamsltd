# Investor-ready refresh: content and verification notes

This PR implements the approved website-improvement task, not a product launch.
Source baseline: c58a21509454f99b3d1c5246bcf47ad478af2205, 13 October 2026.
The detailed owner-review proposal and C01–C13 copy ledger are at
https://massimiliano-s-team.viktor.page/myjams-investor-website-review.

## Structure and design

Journey: mechanism + stage → evidence → rehearsal problem → simplified approach →
research demonstrations → research origin → initial buyer hypothesis → existing
case studies/team/news → investor enquiry through the unchanged Netlify contact form.
The education-first hypothesis is deliberately isolated in `data/en/investor.yml`
under `market`, including an enable switch. It is not a statement of validated demand.

The supplied-deck and reviewed concept are the visual anchors: navy #102235,
teal #51CDCE, light #F6F8F9, ink #15283A, body #435C70, muted #C4D5E0, white;
Arial; square corners; thin separators. The research photograph is reused from
the existing website, not new artwork. The concept blends sober typography and
institutional research captions, with light proof/explanation bands as its deviation.
Responsive values: 62px desktop / 46px mobile hero, 40px / 34px section headings,
18px / 17px body, 24px spacing base, 48–72px desktop grid gaps, 22px mobile inset.
The visual-review pass also strengthens article heading contrast/weight and separates author/date rhythm without changing article facts.
No fabricated software UI, stock photography, new logo or fake playable demo is added.

## Claim traceability

| IDs | Public content | Evidence / boundary |
| --- | --- | --- |
| C01, C02 | Developing timing-adaptive rehearsal with recorded musicians; integrated system under development | Existing `banner`, `showcase`, `about` data and supplied pitch: research approach, not commercial availability |
| C03 | Fixed recordings do not respond to the player's timing | Existing ARME/problem narrative; no learning-outcome claim |
| C04 | £25,000 R&D award; October 2026–April 2027; includes VAT | Existing grant article + funding acknowledgement; VAT qualifier in supplied pitch; not cash received or investment raised |
| C05, C06, C12 | ARME/University of Birmingham origin, guitar/quartet research descriptions and qualified research image | Existing research content/image; not endorsement, IP ownership or finished product validation |
| C07 | Tutors/learners and education organisations as prospective buyers | Latest pitch's explicitly proposed buyer hypothesis; no active/signed pilots |
| C10 | Company number 16456809, England & Wales | Companies House incorporation certificate, checked 8 December 2026: Registrar of Companies for England and Wales; registered office situated in England and Wales |
| C11 | Discuss investment / enquiry invitation | Editorial invitation only; no round, amount or terms |

Company verification: https://find-and-update.company-information.service.gov.uk/company/16456809
Certificate (first page):
https://find-and-update.company-information.service.gov.uk/company/16456809/filing-history/MzQ2Njc2NzQ1NmFkaXF6a2N4/document?format=pdf&download=0
No address is reproduced. The article dated June 2024 is intentionally unchanged.

## Credibility behaviour

- Page-specific title, description, canonical, Open Graph and Twitter metadata.
- Canonical/share URLs use `params.canonical_base_url` independently of preview origins.
- Netlify preview/branch builds use `DEPLOY_PRIME_URL` for navigation and assets, so
  reviewers do not accidentally leave the preview when opening an article.
- Broken byline author links become plain author text; the dead Obi Robotics link
  is removed without changing the biography's wording.
- Hidden sample posts do not render, even under `--buildDrafts`; empty taxonomies
  are disabled. Sitemap excludes hidden/noindex/404/confirmation pages.
- Production build stops publishing drafts, expired and future-dated content by default.
- Existing contact fields, delivery route, funder logos and acknowledgement wording stay intact.

## Owner-dependent open items (not added by this PR)

- Choose education-first vs guitarist positioning before merging; education-first is the reversible default.
- Resolve the June 2024 founding / 19 May 2025 incorporation chronology and formal spin-out wording.
- Resolve the Growth Lab article date/2026 body chronology; no unsupported date correction made.
- Confirm processing facts and supply an accurate privacy notice; approve an end-to-end form-delivery test.
- Confirm current team biographies/roles, image selection and rights; no new biographies added.
- Confirm any public roadmap dates/status; no roadmap added.
- Decide whether to publish the £250k ask; it stays private.
- Demonstrations section now carries owner-supplied ARME research media (two short silent loops, three photos; captions say research footage). Confirm performer consent/rights for each item; guitar-duet and quartet-tap footage itself was not supplied.
- Confirm imagery/performance/IP rights, funder acknowledgement conditions and final statutory trading disclosures.
- Any custom domain/mailbox requires a separate owner decision; no domain or email change here.

## Reproduce checks

Use Hugo 0.147.2 extended and Go 1.24.3. Run `npm run test:unit` in the source checkout.
In a **throwaway copy** (project-setup moves source directories), run:

```sh
npm run project-setup
HUGO_MODULE_PROXY=https://proxy.golang.org GOPROXY=https://proxy.golang.org npm run build
npm run test:site
```

`test:site` checks built HTML metadata, absolute share targets, internal destinations,
image/asset links, fragment targets and sitemap hygiene. It does not submit the
contact form, verify external blocked destinations, or validate research performance.
No existing lint or type-check command exists; this is a static Hugo site, not TypeScript.
