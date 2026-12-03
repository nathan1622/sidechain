# Redesign prototype, branch `redesign-2026-12`

Not live. `main` is what GitHub Pages serves, and this branch has not been pushed.

## Preview

    cd ~/claude-scratch/website-redesign/site
    python3 -m http.server 8000

Open http://localhost:8000/. Paths are absolute (`/style.css`), so opening the files directly does not work. The contact form posts to the real Web3Forms inbox, so a test message arrives for real.

## What is here

- `index.html`, `consultancy/`, `production/`, `crew/`: new pages, plain HTML, no script.
- `contact/`, `terms/`, `privacy/`: text, form, Web3Forms key and legal identification unchanged. The video background, the corner logo and the close button were replaced by the shared header and footer, and the two scripts that served them were removed.
- `style.css`: rewritten. Bump `?v=` in every HTML file when it changes.
- `img/*.svg`: line drawings. `python3 _tools/draw.py` regenerates five of them. `arch-waves.svg` is hand-written.
- `og-card.png`: new social card, source in `_tools/og-card.html`.
- Removed: `hero-loop.mp4`, `hero-video.mp4`, `hero.jpg`, `_tools/pingpong.swift`. They are still on `main` and in the history.
- `_docs/`: this file, `PROPOSAL.md`, `IMAGE-PROMPTS.md`. Folders starting with an underscore are not published by GitHub Pages.

## Copy to check before it goes live

The copy is a draft written from what the notes say about how Sidechain works. Nathan should confirm or change:

- "Based in Belgium", "in Belgium and abroad".
- Tuning: "the settings as loaded in the amplifiers" and "a short note on what was changed" as standard deliverables.
- RF: "someone on site to scan and adjust on the day", and a technician on the receivers on larger jobs.
- Noise: that we offer this to clients at all, and the wording of the disclaimer.
- Production: nothing says who supplies the equipment (own stock or a rental supplier). That sentence is missing on purpose.
- Crew: "Less experience is fine if you want to learn."
- The tagline "Plug in where complexity starts" and the pillars People / Knowledge / Engineering are not in the prototype.

## What GPT (Codex) contributed

Codex ran read-only three times through `codex exec -s read-only`. It wrote nothing to the repo itself.

**1. Positioning, written before it saw Claude's directions.**
- Kept: its first direction matched Claude's (same structure, same h1). Its hero sentences are on the home page almost word for word.
- Kept: the `/crew/` page, the crew link in the main navigation, and asking applicants what they did on a recent show and where they are based.
- Kept: its warning that RF and system design appear on both service pages. Both pages now say the work is also available in parts.
- Not built: its one-page direction and its "lead with the system plan" direction. Both are in `PROPOSAL.md` as directions 2 and 3.

**2. Graphics, four SVG candidates.**
- Kept: `arch-waves.svg`, unchanged apart from a title. It uses the outer line of the arch in `logo.svg`.
- Kept as an idea: the stepped seating from its coverage fan, redrawn in `array-section.svg`.
- Dropped: its SPL field and coverage fan (the generated versions have computed contours and one ray per box) and its impulse response (too rough next to the others).

**3. Critique of the prototype, 11 findings.**
- Fixed: rigging loads now say "predicted" and "for the rigger to check". The noise section no longer promises a comparison with permit limits. It compares options at agreed locations, next to a limit the client supplies.
- Fixed: the consultancy intro no longer assumes the client already has a supplier and crew.
- Fixed: production says roles are agreed per job. RF covers "the wireless you list for us". A technician on the receivers is "on larger jobs".
- Fixed: crew wording on the production page, a button at the top of the crew page, and the form asks for the role.
- Fixed: heading structure on Production (one h2, event types as h3, crew in its own section) and the unnamed region on Crew.
- Fixed: four headings and the closing line that read as slogans or groups of three. The tuning sentence was split.
- Fixed: thin lines at phone width (stroke widths held in screen pixels on three drawings, dashed trace on the tuning drawing) and the tuning drawing no longer calls itself measured.
- Not done, pre-existing on the contact page, which was to stay intact: the form has no `method` or `action`, so if the script fails the browser sends a GET with the message in the URL. `novalidate` switches off the browser's email check. After a successful send the live region is removed and focus is not moved. These are worth fixing in a separate change.
- Not done: renaming the nav link to "Join the crew" (it wraps the navigation at 390 px; the page title and the links to it do say "Join the crew"), and moving the hero drawing below the service list on phones (the two buttons already sit above it).
- Not done: removing "fashion shows, congresses and festivals" as a group of three. It is the actual list of what we work on.
- Already done before the review finished: new pages in `sitemap.xml`.

**4. Image prompts.** Three of the five prompts in `IMAGE-PROMPTS.md` are Codex's, labelled.
