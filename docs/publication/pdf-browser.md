# Browser for the PDFs (`make_pdf.py`)

The PDFs of the parts are printed by Chromium from the built pages (`publication/tools/make_pdf.py`). Since 2026-12-26
(infrastructure branch `infra/clean-browser`):

| Rule | How |
|---|---|
| One browser build everywhere | Playwright's own Chromium, build **1248** (Chromium 156.0.8078.4), installed by **Playwright 1.64.1** (`PLAYWRIGHT_VERSION` in `make_pdf.py`). Locally: `npx playwright@1.64.1 install chromium`. CI and the release workflow install the same version before printing (`npx --yes playwright@1.64.1 install --with-deps chromium`) |
| No installed Chrome or Edge | `make_pdf.py` looks only in the Playwright folder (`PLAYWRIGHT_BROWSERS_PATH`, or the platform default). A `CHROME` value that points to an installed Chrome or Edge is refused. On a personal computer an installed browser can attach a new profile to the user's account |
| Isolated profile | Each print gets a new temporary profile `make-pdf-*`, with sync, extensions, component updates and background networking off. Chromium and its child processes are ended and the profile deleted after every print, also after a failure or a timeout; if the profile cannot be deleted the run fails |
| Local pages only | Chromium runs without its sandbox (as Playwright does by default), so only the local build pages are opened |

`tests/test_make_pdf_browser.py` (run by `build.yml`) checks the refusal of installed browsers, the deletion of the profile
after success, failure and timeout, and that every workflow running `make_pdf.py` installs exactly `PLAYWRIGHT_VERSION`
first.

**Changing the Chromium build** changes the layout of the PDFs (line breaks, page breaks). Change `PLAYWRIGHT_VERSION` and
`PLAYWRIGHT_BUILD` together with the workflows, in a separate infrastructure change, and compare the PDFs of a rehearsal
with the previous ones (page counts, the scaling check, bookmarks, a visual comparison) before a release. Release PDFs are
made by the release workflow, not locally.

## Difference from the PDFs made before the change

Compared with the r4 rehearsal PDFs (installed Chrome 157 with a temporary profile, same HTML), the pinned Chromium
**hyphenates** (Bikeshed's stylesheet sets `hyphens: auto`). Playwright's Chromium carries its hyphenation dictionaries in
the build folder; installed Chrome downloads them into its normal user profile, so with a temporary profile it had none
and did not hyphenate. Page counts, page size, scaling, bookmarks, fonts, images, covers and the identity check are
unchanged for the seven published parts; within the pages, paragraphs and some table cells break differently, and in
Part 7 one heading moves from page 18 to page 17. The comparison is in the owner's Campaign 13 papers
(`browser-migration/MIGRATION-REPORT.md`). Published PDFs are not affected: for a version that is already published,
`assemble_site.py --pdfs` puts the published file in the version folder and drops the new print; a PDF printed by
`make_pdf.py` becomes the PDF of a version only for a new version, and then it is printed by the release workflow.
