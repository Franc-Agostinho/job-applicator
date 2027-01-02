# Job Applicator

A personal job application assistant built on [Claude Code](https://claude.com/claude-code).
Give it a job posting and it writes a CV and cover letter tailored to that role,
using only facts from your own profile, then exports both to clean PDFs.

It needs no API key: everything runs inside Claude Code on a Claude subscription.

## What it does

- **Analyses the posting.** Lists the must-have and nice-to-have requirements,
  marks each as met, partial or missing (citing your profile), picks out the
  keywords to mirror, and gives a fit score from 1 to 10.
- **Names the gaps.** Anything the posting asks for that your profile lacks is
  listed openly, with questions that could close it. Nothing is made up.
- **Tailors the CV.** Reorders and rewords your experience around the role, in
  the posting's own terms where they're true. At most two pages, every link kept.
- **Writes the cover letter.** 250–400 words, addressed to a named contact when
  the ad or page shows one, built on your own stories and numbers.
- **Exports to PDF.** Renders Markdown to styled PDFs with headless Chrome or Edge.
- **Tracks applications.** Adds a row per application to `applications.csv`.

## How it stays honest

Your `profile/` folder is the only source of truth. The rules in
[`CLAUDE.md`](CLAUDE.md) forbid inventing employers, titles, dates, metrics,
skills or tools. When a fact would help but isn't in your profile, Claude asks
you and offers to add it, instead of guessing. Every CV and letter goes through
a self-check against the profile before it's finished.

## Requirements

- [Claude Code](https://claude.com/claude-code)
- [uv](https://docs.astral.sh/uv/) and Python 3.14+ (for the PDF renderer)
- Google Chrome, Chromium or Microsoft Edge (used headless to print PDFs)

## Setup

```sh
git clone https://github.com/<your-user>/job-applicator.git
cd job-applicator
uv sync
mkdir profile
cp examples/*.md profile/
```

Then fill in the three files in `profile/`:

| File | What goes in it |
| --- | --- |
| `master_cv.md` | Everything: every role, project, skill, degree and publication, with links. Longer is better; it gets trimmed per job. |
| `stories.md` | Achievements told as short stories with numbers, used in cover letters. |
| `preferences.md` | Target roles, locations, tone, languages, and anything to avoid. |

## Usage

Open Claude Code in the project folder and run:

```
/tailor https://company.com/careers/some-job
```

or run `/tailor` and paste the job ad (needed for sites behind a login, such as
LinkedIn). Claude shows you the fit score, gaps and any questions, then writes
the files to `jobs/<date>-<company>-<role>/`:

```
jobs/2026-01-15-acme-data-engineer/
├── posting.md        # the ad, verbatim, with its source URL and contacts
├── analysis.md       # requirements, keywords, fit score, gaps
├── cv.md             # the tailored CV
└── cover_letter.md   # the tailored cover letter
```

To make PDFs:

```
/cv-pdf                 # PDFs for the latest application
/cv-pdf my general CV   # a general, non-tailored CV in output/general/
```

The renderer also works on its own:

```sh
uv run python scripts/render_pdf.py jobs/<folder>/cv.md
uv run python scripts/render_pdf.py jobs/<folder>/cover_letter.md --style letter
```

If no browser is found, set `JOB_APPLICATOR_BROWSER` to the path of Chrome or Edge.

## Project layout

```
.claude/skills/   /tailor and /cv-pdf workflows
examples/         blank profile templates
scripts/          render_pdf.py (Markdown → HTML → PDF)
templates/        cv.css and letter.css
.github/workflows CI, branch enforcement and version bump
Makefile          make check: the CI checks, locally
CLAUDE.md         the rules Claude follows
profile/          your data            (gitignored)
jobs/             one folder per job   (gitignored)
output/           general CV output    (gitignored)
applications.csv  application tracker  (gitignored)
```

## CI/CD and branch workflow

```
feature/* ──PR──▶ dev ──PR──▶ main
             │            │
             │            └─ branch-enforcement (source must be dev) + CI
             └─ CI: black · ruff · ty on scripts/
                (merged) → version bump on dev + "vX.Y.Z" label
```

- The **version is only bumped on `dev`** (after a PR is merged); `main` promotes
  the same commit, so the branches never diverge.
- Bump level: label the PR `bump:major` / `bump:minor` / `bump:patch` to choose it.
  Otherwise it's `major` if the PR body contains `BREAKING CHANGE`, `minor` if
  files were added or removed under `scripts/`, `templates/` or `.claude/skills/`,
  else `patch`.
- The bump commit is pushed to `dev` with a **deploy key** (`DEPLOY_KEY` secret),
  which is a bypass actor on the `merge to dev` ruleset.

The rulesets are set on GitHub (**Settings → Rules → Rulesets**), not in the repo:

| Ruleset | Branch | Requires | Bypass |
| --- | --- | --- | --- |
| `merge to dev` | `dev` | PR, `ci / code-quality` check, resolved review threads; merge or squash | deploy key (always), repo admin (PR only) |
| `merge to main` | `main` | PR from `dev`, `branch-enforcement / enforce` + `ci / code-quality` checks, resolved review threads; merge commits only | deploy key (always), repo admin (always) |

No approving review is required. Both rulesets also block deleting the branch
and force-pushing. Run `make check` to run the CI checks locally.

## Privacy

`profile/`, `jobs/`, `output/` and `applications.csv` are gitignored, so your
personal data never leaves your machine through git. Claude only writes files:
it never submits an application or contacts anyone.
