# Prevent the Ring · publication checkpoint

Objective: document a working household installation and publish the evidence at https://preventthering.org. The project is informational. No caller records or household configuration belong here.

## 2026-12-14

Preserved the standalone technical history, deployment reports and proposed usage policy. Public source inspection does not activate a license. The phone and its reporting job operate independently of the site.

The website includes the household observation, screening decisions, methodology, technical explanation, approved statement and an archive of original outreach. The December 14 review covers 53 sent emails, five reported forms and nine incoming messages. Exclude unsuccessful addresses. Keep quotations verbatim, remove private contact details, and distinguish acknowledgments from evaluation. The trust-list size is a dated aggregate outside the automated event and call counts.

## Deployment

Cloudflare Pages project preventthering tracks main. Use no framework, default root, no environment variables, build command `python3 tools/build_site.py`, output directory `website`. Only that directory is public on Pages. Run the build from the repository root in a clean checkout. The checked-in HTML provides a dated baseline. The build refreshes the labeled blocks from the validated README on each push and reads recent README revisions for the cumulative chart. It never connects to the telephone service. A failed build must leave the last good deployment in place.

Run `python3 -B -m unittest discover -s tests` and the build. Preview with a static host supporting extensionless HTML URLs. Verify the event counts and call totals against the marked README section, then check a narrow viewport, keyboard navigation and the correspondence links. Before publication, confirm the production hostname, HTTPS, subsequent automated build and GitHub visibility. Keep mail routing separate from Pages.
