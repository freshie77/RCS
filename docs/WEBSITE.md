# Prevent the Ring · publication checkpoint

Objective: document a working household installation and publish the evidence at https://preventthering.org. The project is informational. No caller records or household configuration belong here.

## 2026-12-14

Preserved the standalone technical history, deployment reports and proposed usage policy. Public source inspection does not activate a license. The phone and its reporting job operate independently of the site.

The website includes the household observation, screening decisions, methodology, technical explanation, approved statement and an archive of original outreach. The December 14 review covers 53 sent emails, five reported forms and nine incoming messages. Exclude unsuccessful addresses. Keep quotations verbatim, remove private contact details, and distinguish acknowledgments from evaluation. The trust-list size is a dated aggregate outside the automated event and call counts.

## Deployment

Cloudflare Pages project preventthering tracks main. Use no framework, default root, no environment variables, build command `python3 tools/build_site.py`, output directory `website`. Only that directory is public on Pages. Run the build from the repository root in a clean checkout. The checked-in HTML provides a dated baseline. The build refreshes the labeled blocks from the validated README on each push and reads recent README revisions for the cumulative chart. It never connects to the telephone service. A failed build must leave the last good deployment in place.

Run `python3 -B -m unittest discover -s tests` and the build. Preview with a static host supporting extensionless HTML URLs. Verify the event counts and call totals against the marked README section, then check a narrow viewport, keyboard navigation and the correspondence links.

## Verified launch state · December 14

The site is written from my point of view. Keep the statement verbatim and maintain the original messages separately from explanatory copy. On the Pages production address, all six pages passed navigation, correspondence rendering and automated accessibility checks at 320, 768 and 1440 pixels. The statement matched the approved original. The public repository was verified by anonymous clone after a complete history review. The source tree, reporting code and historical statistics remain intact. The eight automated tests passed.

The existing scheduled publisher was run manually as an end-to-end check. Its README-only commit 4591517 automatically triggered a successful production build. The published figures advanced from 488 to 491 log events and from 108 to 111 tracked calls. An unchanged run made no new commit. Pages uses a shallow clone, so the build fetches recent public history for the chart. If unavailable, it uses verified baseline points from docs/tracked-history.csv and the current README.

Production URL: https://preventthering.org. The apex is a proxied CNAME to preventthering.pages.dev. HTTP redirects to HTTPS. All seven routes passed browser checks at the custom domain. The certificate covers the apex, and the rendered correspondence matches the source text. Pages serves only website assets. The existing IONOS MX and TXT records were preserved. The Contact page lists Joshua Farrell and preventthering@gmail.com. GitHub Issues remains available for public technical discussions. The contact page uses direct email and requires no domain mail routing changes.

Homepage layout decision · December 14. Group the three screening event counts together. Render individually tracked calls in a separate row with their own coverage dates. The outreach and statement previews use headings and links without duplicate labels.

December 14 clarification. Distinguish the operator’s screening and trust policies from any subscriber interface. A provider decides whether and how to expose those choices. The household uses automatic trust and allows calls through on specified screening errors.

Correspondence layout · December 14. Each dated entry contains its complete published text, including repeated passages. Keep the organization and date dropdowns, original wording and privacy redactions.

Recipient categories · December 14. Selecting a category shows only that group. Show all restores the full directory. Preserve message links, browser history and the complete no-script archive.

Homepage follow-up · December 14. Contact prioritizes email, with the public repository and issue tracker secondary. Correspondence counts state separately the outgoing emails, submitted forms and organization entries. Results repeats the tracked-call total in its own visually distinct summary.

Final outreach qualification · December 14. The homepage demonstration uses the captioned, user-supplied 51-second MP4, self-hosted on Pages with a local poster and native keyboard-accessible controls. It replaces the earlier YouTube embed; the How it works / Contact me actions remain. Dynamic statistics separate event and call-ID reporting periods and explain the older 319 records without IDs. Contact invites implementation, integration, technical evaluation, licensing and partnership, media, and consumer-protection inquiries. All seven pages passed live browser rendering at four viewport widths, including correspondence category controls, email copy, and automated accessibility checks. The video must remain click-to-play, preload none, and use no third-party player or tracking. Commit b24831d passed all eight automated tests and deployed successfully. The live 20.5 MB MP4 returned HTTP 200 and played for more than three seconds at 390 px and 1440 px without horizontal overflow.
