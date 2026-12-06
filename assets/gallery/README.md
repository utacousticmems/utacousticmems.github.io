# Gallery photos

Every photo in these folders appears on the website's [Gallery page](https://utacousticmems.github.io/gallery/) about a minute after you upload it. One folder is one album.

## Add photos

1. Open the album folder here on GitHub (for example `team-building`).
2. Click **Add file → Upload files** and drag your photos in (up to 100 at a time).
3. Click **Commit changes**.

## Before you upload

- **JPG or PNG only.** iPhone `.HEIC` files do not show in most browsers. Export them as JPEG first.
- **Shrink big photos.** A phone photo is often 3 to 8 MB. Resize it to about 2400 pixels on the long side (usually under 1 MB) so the page loads quickly and the site stays within GitHub's 1 GB limit. On a Mac: open the photo in Preview, **Tools → Adjust Size**, then **File → Export** as JPEG.
- **Name files so they sort by date,** such as `2026-10-lake-travis-1.jpg`. Lowercase, hyphens, no spaces. The newest name is shown first, and the first photo of an album is shown large. To show a different photo large, add `cover: file-name.jpg` under the album in `_data/gallery.yml`.
- **This site is public.** Upload a photo only if everyone in it is fine with being shown. Nothing with unpublished results, proposal text, or anything under NDA or export control on a screen, whiteboard or bench in the background.

## Start a new album

On the `assets/gallery` page click **Add file → Upload files** and drag in a whole folder of photos. The folder name becomes the album name (`summer-bbq-2026` is shown as "Summer bbq 2026"). To set a nicer title, a description or the order of albums, add the folder to `_data/gallery.yml`.

## Group photos inside an album

A folder inside an album folder is shown as its own group, with a heading, inside that album. The Conferences album uses one folder per conference, such as `conferences/2026-05-asa-philadelphia`. To add a group, open the album folder, click **Add file → Upload files** and drag in a whole folder of photos. Start the folder name with the date so the newest group comes first. To set its heading, add a line under the album's `sections:` in `_data/gallery.yml`:

```yaml
- folder: conferences
  title: Conferences and travel
  sections:
    2026-05-asa-philadelphia: ASA meeting in Philadelphia, May 2026
```

## Captions (optional)

In `_data/gallery.yml`, under the album, add a line per photo:

```yaml
- folder: team-building
  title: Team building
  captions:
    2026-10-lake-travis-1.jpg: Kayaking on Lake Travis, October 2026
```

## Tall photos (optional)

Tiles are wider than they are tall, so a tall (portrait) photo loses its top and bottom in its tile; the photo viewer still shows all of it. If faces get cut off, choose the spot to keep in view in `_data/gallery.yml`, under the album. The second number moves the view down (the default is `50% 40%`):

```yaml
  focus:
    phd-graduation-1.jpg: 50% 60%
```

## Remove a photo

Open the photo on GitHub, click the **…** menu at the top right, then **Delete file** and **Commit changes**.

## Faster loading (for whoever maintains the site)

The page shows small copies of each photo in its tiles, kept in `assets/gallery-thumbs/`, and opens the full photo only when someone clicks it. A new photo without copies still shows, it just loads more slowly on phones. To make the missing copies (and remove copies of deleted photos), run this from the top folder of the repository: `python3 .github/scripts/make_gallery_thumbs.py` (needs Pillow).
