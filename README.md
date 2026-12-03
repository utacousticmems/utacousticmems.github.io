# UT Acoustic MEMS Group (Hall Lab) website

Public website and group wiki for the UT Acoustic MEMS Group, also known as the Hall Lab (Prof. Neal A. Hall, UT Austin ECE).
Built with [Jekyll](https://jekyllrb.com/) and hosted free on GitHub Pages.

## Put it online (one-time, about 10 minutes)

1. **Create a GitHub organization** for the group, e.g. `utacousticmems` (github.com → your avatar → *Your organizations* → *New organization* → Free). Add Dr. Hall and current students as owners or members, so the site outlives any one student.
2. **Create a public repository** in that organization named exactly `utacousticmems.github.io`. That name gives the site the address `https://utacousticmems.github.io` with no extra setup.
   - If you use another name (e.g. `hall-group`), the address becomes `https://<org>.github.io/hall-group/`, and you must set `baseurl: /hall-group` in `_config.yml`.
3. **Upload these files.** Easiest: on the new repo page click *uploading an existing file* and drag in everything in this folder (including the hidden-looking `_data`, `_layouts`, `_wiki` folders). Or with git:
   ```bash
   git init && git add . && git commit -m "Group website"
   git branch -M main
   git remote add origin https://github.com/utacousticmems/utacousticmems.github.io.git
   git push -u origin main
   ```
4. **Turn on Pages:** repo → *Settings* → *Pages* → *Build and deployment* → Source: *Deploy from a branch* → Branch: `main` / `(root)` → *Save*. The site is live in 1–2 minutes.
5. **Set `repo_url`** in `_config.yml` to the repo's URL so the "edit this page on GitHub" links on wiki pages appear.
6. **Point the old site here.** In the old Google Site, replace the home page with a short note and link to the new address (Google Sites cannot do a true redirect).
7. Optional: a custom domain (e.g. a UT subdomain) can be added later under *Settings → Pages → Custom domain*.

## Everyday editing (no coding)

Open a file on GitHub, click the pencil icon, edit, *Commit changes*. The site rebuilds in about a minute.

| To change… | Edit |
|---|---|
| Papers | `_data/publications.yml` (new papers with a DOI arrive by themselves as a weekly pull request; see the wiki page *Automatic publication updates*) |
| People, alumni, "where our PhDs go" | `_data/people.yml` |
| Alumni dissertations and theses | `_data/dissertations.yml` (newest at top) |
| News | `_data/news.yml` (newest at top) |
| Research areas | `_data/research.yml` |
| Gallery photos | upload to `assets/gallery/<album>/` (they appear automatically); album titles and captions in `_data/gallery.yml` |
| Wiki pages | `_wiki/*.md` (start from `_templates/wiki-page.md`) |
| Wiki sections | `_data/wiki_categories.yml` |
| Useful links page (linked from the footer) | `_data/links.yml` |
| Home / Join / Visit text | `index.html`, `join.html`, `visit.html` |
| Piezo Studio page (top menu) | `studio.html`. The app it launches, `piezo-studio/`, is a compiled copy built from the group's private piezo-studio repository: rebuild it there instead of editing it here |
| Images | `assets/img/`, people photos `assets/people/`, wiki images `assets/wiki/` |

Full how-to with examples: the wiki page *Editing this site* (`_wiki/editing-this-site.md`).

**Keep it public-safe.** This repo and site are public. No P-card or account details, vendor contacts, door codes, NDA or export-controlled material, proposal text, or unpublished results. Those go in the internal wiki.

## Preview on your computer (optional)

```bash
bundle install          # first time only; needs Ruby
bundle exec jekyll serve
# open http://localhost:4000
```

## What's where

```
_config.yml              site settings (title, baseurl, repo_url)
_data/                   people, publications, news, research areas, wiki sections
_wiki/                   one Markdown file per wiki page
_layouts/, _includes/    page templates (rarely need changes)
assets/css/site.css      all styling (colors and fonts at the top; Libre Franklin, UT's web typeface)
assets/img/              research photos and journal covers
assets/gallery/          gallery photos, one folder per album (see the README in that folder)
assets/gallery-thumbs/   small copies of the gallery photos for fast loading (.github/scripts/make_gallery_thumbs.py)
assets/icons/            site icons for browser tabs and phones (favicon.ico sits at the top level)
assets/img/social-preview.jpg  picture shown when a page is shared on LinkedIn, Slack, iMessage...
assets/video/            recruiting film (1080p, compressed to 32 MB) and poster frame
.github/publications-bot/  weekly check for new papers (settings in settings.yml)
```

## To do

- [ ] Add photos for people (`assets/people/`, square JPG, at least 400 px).
- [ ] Fill in alumni current positions (`now:`) in `_data/people.yml`.
- [ ] Re-upload the photos and screenshots from the old wiki pages (DSE, FIJI ALD, mask design, RIE) to `assets/wiki/`.
- [ ] Confirm the FIJI ALD thickness numbers (the old page's numbers disagree with each other).
