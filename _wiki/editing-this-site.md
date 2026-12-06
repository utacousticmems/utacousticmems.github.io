---
title: Editing this site
category: Getting started
order: 2
description: How to add a paper, a person, a news item or a wiki page. No coding needed.
authors: [UT Acoustic MEMS Group]
updated: Nov 2026
---

Everything on this site lives in a GitHub repository. You can edit any of it in the browser: open the file on GitHub, click the **pencil** icon, make your change, and click **Commit changes**. The site rebuilds itself in about a minute.

## Where things live

| To change… | Edit this file |
|---|---|
| A paper | `_data/publications.yml` |
| An alumni dissertation or thesis | `_data/dissertations.yml` |
| A person, or move someone to alumni | `_data/people.yml` |
| A news item | `_data/news.yml` |
| A research area | `_data/research.yml` |
| Gallery photos | upload to `assets/gallery/<album>/`; titles and captions in `_data/gallery.yml` |
| A wiki page | `_wiki/<page-name>.md` |
| The Useful links page (linked from the footer) | `_data/links.yml` |
| Home, Join, Visit pages | `index.html`, `join.html`, `visit.html` |
| Images | `assets/img/` (people photos in `assets/people/`, wiki images in `assets/wiki/`) |

## Add a paper
New papers with a DOI are found automatically every Monday and arrive as a pull request for someone to check and merge. See [Automatic publication updates]({{ '/wiki/publication-updates/' | relative_url }}). Add a paper by hand only if it has no DOI (most patents) or the weekly check missed it. Dissertations and theses go in `_data/dissertations.yml` instead, newest at the top, and show at the bottom of the Publications page.

To add one by hand, copy an existing entry in `_data/publications.yml`, paste it at the top of the right year, and change the fields:

```yaml
- year: 2027
  type: journal          # journal | conference | abstract | preprint | patent | other
  authors: A. Student, B. Student, N. A. Hall
  title: Title in sentence case
  venue: Journal name
  details: 12(3), 456    # volume(issue), pages or article number
  doi: 10.xxxx/xxxxx     # or url: https://... (for a patent, its patents.google.com page)
  cover: Cover article, March 2027   # optional
  highlight: true        # optional: show under its research area
```

YAML is picky about indentation (two spaces) and about colons inside text. If a title contains a colon, wrap the whole title in double quotes.

## Add yourself
In `_data/people.yml`, add an entry under `phd:` (or `postdocs:` / `undergrads:`). For a photo, upload a square JPG (at least 400 × 400 px) to `assets/people/` and set `photo: yourname.jpg`.

When you graduate, move your entry to `alumni:`, set `degree:` (the People page groups alumni by it) and fill in `now:` with where you went. Once the UT library posts your dissertation or thesis, add it at the top of `_data/dissertations.yml` with the link to its library page.

## Add a news item
Add an entry at the **top** of `_data/news.yml`:

```yaml
- date: 2027-01-15
  title: Short headline
  text: One or two sentences.
  link: https://doi.org/...   # optional
  tag: Paper                  # Paper, Cover, Award, Talks, Recruiting…
```

## Add photos to the gallery
The [Gallery]({{ '/gallery/' | relative_url }}) page builds itself from the photos in `assets/gallery/`. One folder is one album, so there is no file to edit.

1. On GitHub, open the album folder, for example `assets/gallery/team-building`.
2. Click **Add file → Upload files**, drag your photos in (up to 100 at a time), then **Commit changes**.

They show up on the site in about a minute. An album stays hidden until it has its first photo.

Before you upload:

- **JPG or PNG only.** iPhone `.HEIC` files do not show in most browsers; export them as JPEG first.
- **Shrink big photos** to about 2400 pixels on the long side, usually under 1 MB. On a Mac: open in Preview, **Tools → Adjust Size**, then **File → Export** as JPEG. The whole site has to stay under GitHub's 1 GB limit.
- **Name files so they sort by date,** such as `2026-10-lake-travis-1.jpg` (lowercase, hyphens, no spaces). The newest name comes first, and the first photo of an album is shown large. To show a different photo large, add `cover: file-name.jpg` under the album in `_data/gallery.yml`.
- **Ask first.** The site is public, so upload a photo only if everyone in it is fine with being shown, and check the background for screens or whiteboards with unpublished work.

**New album:** on the `assets/gallery` page, click **Add file → Upload files** and drag in a whole folder of photos. The folder name becomes the album name. To give it a nicer title, a description, or a place in the order, add it to `_data/gallery.yml`.

**Groups inside an album:** a folder inside an album folder is shown as its own group with a heading, for example one folder per conference in `assets/gallery/conferences/`. Start the folder name with the date (`2026-05-asa-philadelphia`) so the newest comes first, and set its heading under `sections:` in `_data/gallery.yml`.

**Captions** are optional. In `_data/gallery.yml`, under the album:

```yaml
- folder: team-building
  title: Team building
  captions:
    2026-10-lake-travis-1.jpg: Kayaking on Lake Travis, October 2026
```

**Tall photos:** tiles are wider than they are tall, so a tall photo loses its top and bottom in its tile (the photo viewer still shows all of it). To keep faces in view, add `focus:` under the album in `_data/gallery.yml` with a line like `phd-graduation-1.jpg: 50% 60%`; a bigger second number shows lower down.

## Write a wiki page
1. Copy `_templates/wiki-page.md` into `_wiki/` and rename it, e.g. `_wiki/ldv-setup.md` (lowercase, hyphens). That name becomes the URL: `/wiki/ldv-setup/`.
2. Fill in the header: `title`, `category` (must match one in `_data/wiki_categories.yml`), `order`, `description` (one sentence; it shows under the title and in Google results), `authors`, `updated`.
3. Write in Markdown. Put images in `assets/wiki/` and reference them as {% raw %}`![caption]({{ '/assets/wiki/your-image.jpg' | relative_url }})`{% endraw %}.

**Keep it public-safe.** No account numbers, P-card details, vendor contacts, door codes, export-controlled or NDA material, or unpublished results. Those go on the internal wiki.

## Preview locally (optional)
```bash
bundle install
bundle exec jekyll serve
# open http://localhost:4000
```
