# The Non-Profit Path, redesigned

A design concept for [nonprofitpath.com](https://nonprofitpath.com/), Gilda Vanderheyden's coaching site. It covers every public page on the current site, including all nine blog posts, and each post keeps its current address.

## See it

**On your computer:** click **Code**, then **Download ZIP**. Unzip it and open `index.html`.

**Online:** https://wjed.github.io/nonprofitpath/. GitHub Pages serves it from the top of the `main` branch, and it updates a minute or two after each push.

While it's a concept, a strip at the top says so, the forms don't send, and search engines are asked to skip it.

## Change something

Edit the files in `src/`, then run:

```
python3 build.py
```

This rewrites the pages at the top of the repo (`index.html`, `about/`, `blog/` and so on), so don't edit those by hand. It needs Python 3 and nothing else.

| To change | Open |
| --- | --- |
| The words on a page | `src/pages/` |
| A post's title, summary or "Try this today" step | `src/posts.json` |
| The 15-minute resets on the home page | `src/resets.json` |
| The videos in Gilda's Gems | `src/gems.json` |
| Which clients are quoted | `src/voices.json` |
| Booking links, email address, preview mode | `src/site.json` |
| Menu and footer | `src/layout.html` |
| Colors and type | the top of `src/site.css` |
| The drawings | `src/drawings/` |

To get the whole site as one HTML file you can email, run `python3 build.py --one nonprofitpath.html`.

## Gilda's words

The posts load from her current WordPress site when someone opens them. So do the privacy policy, the terms, what clients say about her and their photos. If her site can't be reached, a post shows a link to it and a testimonial shows a one-line summary.

To save all of it in this repo instead, run:

```
python3 tools/import_posts.py
python3 build.py
```

It only reads from her site.

## Before it replaces the current site

1. Run the two commands above. Once the old site is off, there's nothing left to load her words from.
2. Give the course a new home. The Operation Mission Impact login still points at her WordPress, at the same address this site would take over. Put the new link in `course_login` in `src/site.json`.
3. Connect the forms in `src/site.json`. `guide_form` takes the form address from Kit (formerly ConvertKit), which her current site uses. `message_form` takes the address from any form service, such as Formspree.
4. In the same file, set `preview` to `false` and `url` to `https://nonprofitpath.com`.
5. Run `python3 build.py`, push, and add the domain under **Settings**, then **Pages**.

Seven of the current addresses have moved, such as `/work-with-me/`. Each one forwards to its new page.

## Credits

The photos and the posts belong to Gilda Vanderheyden. The fonts are [National Park](https://github.com/benhoepner/National-Park) and [Literata](https://github.com/googlefonts/literata), both under the SIL Open Font License. Their licenses are in `src/assets/fonts/`.
