---
name: tailor
description: Tailor the user's CV and cover letter to a job posting. Use when the user runs /tailor, pastes a job ad, or gives a job posting URL or file.
---

# Tailor a job application

Input: a job posting as a URL, pasted text, or a path to a file. If none was
given, ask for it.

## Steps

1. **Load the profile.** Read `profile/master_cv.md`, `profile/stories.md` and
   `profile/preferences.md`. If `profile/` is missing or still holds the blank
   template, stop and tell the user to fill it in first (see `examples/`).

2. **Get the posting.** Fetch the URL, or use the pasted text. If fetching fails
   (login walls, LinkedIn), ask the user to paste the text. Make the folder
   `jobs/<YYYY-MM-DD>-<company>-<role>/` (lowercase, hyphens; today's date) and
   save the ad verbatim to `posting.md` with the source URL at the top.
   Also record, under a `## Contacts` heading in `posting.md`, any person
   named in the ad text (contact, hiring manager, "send your CV to …") and the
   person shown as the poster / recruiter on the page (e.g. LinkedIn's "meet
   the hiring team" or job-poster block), with their title if shown. Write
   "none named" when there is none.

3. **Analyse** → write `analysis.md`:
   - Company, role, location / remote, seniority, salary if stated.
   - Must-have and nice-to-have requirements, each marked ✅ met (citing the
     profile evidence), ⚠️ partial, or ❌ missing.
   - Keywords and tools to mirror.
   - Fit score 1–10 with a one-line reason, and any red flags or mismatches
     with `preferences.md`.
   - Gaps, plus questions for the user that could close them.

4. **Check in.** Show the user the fit score, gaps and questions in a few
   lines. If the fit is under 5, or there are questions, wait for their answer
   before continuing. Otherwise carry on.

5. **Write `cv.md`.** Start from `master_cv.md`. Write a 2–3 line summary aimed
   at this role; reorder and select roles, bullets and skills by relevance;
   reword bullets to use the posting's terms where true; drop irrelevant items.
   Follow every rule in `CLAUDE.md`.

6. **Write `cover_letter.md`.** Hook specific to the company. Map 2–3 stories
   from `stories.md` onto the top requirements. Mention one honest answer to the
   biggest gap if it matters. Clear close. 250–400 words. Lay it out as in
   the `cv-pdf` skill's "Cover letter structure", so the PDF template works.
   **Address it to a named person, never "Dear hiring team" if a name exists.**
   Priority: (1) a person named in the ad text; (2) the poster / recruiter
   shown on the page. Use their full name in the greeting ("Dear First Last,"),
   since gender and preferred form of address aren't known, and put the name
   (plus title, if shown) on the first line of the recipient block. Fall back
   to the hiring team only when neither exists, and say so in the report.

7. **Self-check.** Reread both files against `profile/`. Every claim must be
   traceable; remove or fix any that isn't. Check length limits.

8. **Track.** Add a row to `applications.csv` (create it with this header if
   it's missing):
   `date,company,role,location,url,fit_score,status,folder,notes`
   with status `drafted`.

9. **PDF.** Render both files with the `cv-pdf` skill's renderer
   (`scripts/render_pdf.py`), keeping its structure rules for `cv.md`, and
   check the page limits (CV ≤ 2 pages, letter ≤ 1) and that every link
   made it into the PDF.

10. **Report.** Give the folder path, fit score, the 2–3 strongest selling points
   used, and anything the user should check or decide before sending.
