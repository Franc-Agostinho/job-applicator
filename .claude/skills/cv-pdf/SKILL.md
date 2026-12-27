---
name: cv-pdf
description: Make a PDF of the user's CV or cover letter. Use when the user runs /cv-pdf, asks for a PDF of their CV, a general (non-tailored) CV, or to export a tailored application in jobs/ to PDF.
---

# CV / cover letter to PDF

The renderer is `scripts/render_pdf.py` (Markdown → HTML with
`templates/cv.css` or `templates/letter.css` → PDF via headless Chrome/Edge):

```
uv run --native-tls python scripts/render_pdf.py <file.md> [--style cv|letter] [-o out.pdf]
```

It writes the PDF (and an HTML copy for checking) next to the input.

## Which file

- **A jobs folder** (`jobs/<...>/`, or "the last application"): render its
  `cv.md` and, if present, `cover_letter.md`. Use the newest folder if none
  is named.
- **A specific .md file:** render it.
- **"My CV" / a general CV** (nothing job-specific): write
  `output/general/cv.md` first, as below, then render it.

## Writing the general CV

`profile/master_cv.md` holds everything and is too long to send. Condense it
into a general CV aimed at the target roles in `profile/preferences.md`:

- Follow every hard rule in `CLAUDE.md`: no invented facts, English, no salary.
- At most 2 pages. Lead with the strongest material (the credit-analysis
  achievement with its numbers).
- Keep this structure so the template styles it correctly:
  1. `# Full Name`
  2. One contact line, copied from the master CV, with items separated by
     spaces only. The renderer adds icons:
     `Lisbon, Portugal [me@x.com](mailto:me@x.com) [+351 …](tel:+351…) [handle](https://www.linkedin.com/in/…) [handle](https://github.com/…)`
  3. One headline line in bold, e.g. `**AI Engineer · GenAI & LLM · PhD in Mathematics**`.
     Optionally one more plain line under it (e.g. relocation), shown centred.
  4. `## Summary`: 3–4 lines.
  5. `## Experience`: each role as `### Title — Company, Place`, then a line
     with dates only, then bullets.
  6. `## Projects`, `## Education` (same `###` + dates shape), `## Skills`
     (bold category, then a comma list), `## Publications`, `## Languages`.
- Keep every link from the master CV as a Markdown link (see `CLAUDE.md`
  rule 6): `[LinkedIn](https://...)` in the contact line,
  `### Title — [Company](https://...), Place` in headings, `[DOI](...)` on papers.
- No HTML comments or TODOs in the output.

## Cover letter structure

`templates/letter.css` styles a letter laid out like this (one page only):

```
# Full Name

**Headline from the master CV**

<contact line, exactly as in the CV: the renderer adds icons and moves it to the page footer>

27 December 2026
{: .date }

**Hiring team or person**  
Company  
City, Country
{: .recipient }

**Re: Role title (role number if given)**
{: .subject }

Dear …,

…body…

Kind regards,
{: .closing }

Full Name
{: .signature }
```

## After rendering

1. Check the page count:
   `uv run --native-tls python -c "import re,sys;print(len(re.findall(rb'/Type\s*/Page[^s]', open(sys.argv[1],'rb').read())))" <file.pdf>`
   If a CV is over 2 pages, or a letter over 1, shorten the Markdown and
   render again.
2. Check the links survived: the script prints how many links the PDF holds.
   For a CV it should match the number of links in the Markdown; if not, fix
   the Markdown and render again.
3. Give the user the full path to each PDF, and say what was left out of the
   master CV, so they can ask for it back.
