# Job Applicator — job application assistant

This repo is a workspace where Claude Code tailors a CV and cover letter for
each job application, using the user's real profile as the only source of truth.

## Layout

- `profile/` — the user's personal data (gitignored). Source of truth.
  - `master_cv.md` — everything: every role, project, skill, education.
  - `stories.md` — achievements told as short stories with numbers, for cover letters.
  - `preferences.md` — target roles, locations, tone, language, things to avoid.
- `examples/` — blank copies of the profile files (tracked in git).
- `jobs/<YYYY-MM-DD>-<company>-<role>/` — one folder per application (gitignored):
  - `posting.md` — the job ad, verbatim, with source URL.
  - `analysis.md` — requirements, keywords, fit score, gaps.
  - `cv.md` — the tailored CV.
  - `cover_letter.md` — the tailored cover letter.
- `applications.csv` — tracker, one row per application (gitignored).
- `.claude/skills/tailor/` — the `/tailor` workflow.

## Hard rules

1. **Never invent anything.** No made-up employers, titles, dates, numbers,
   skills, certifications or tools. Every claim in a CV or letter must trace back
   to `profile/`. Rewording and reordering is fine; fabricating is not.
2. **Name the gaps.** When the posting asks for something the profile lacks, put
   it under "Gaps" in `analysis.md`. Don't cover it up. Suggest honest framing
   (related experience, willingness to learn) only where the profile supports it.
3. **Ask, don't guess.** If a fact would strengthen the application but isn't
   in the profile (e.g. a metric), ask the user and offer to add it to `profile/`.
4. Language: follow `preferences.md` (currently: CV always in English; cover
   letter in Portuguese if the posting is in Portuguese, otherwise English).
   Never mention salary expectations.
5. CV: at most 2 pages, reverse chronological, plain Markdown that converts
   cleanly (no tables for layout, no icons). Mirror the posting's key terms
   where they're true.
6. **Links are required.** Carry every Markdown link in `profile/master_cv.md`
   into each CV: email, LinkedIn and GitHub in the contact line; employers and
   universities in their headings; DOIs on publications; repos on projects.
   Never drop a link or show a bare handle without its link, and never guess a
   URL that the profile doesn't hold.
7. Cover letter: 250–400 words, specific to the company and role, no clichés
   ("I am writing to express my interest…", "team player", "passionate").
8. Never submit applications or contact anyone. Only produce files.
