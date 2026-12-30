# The lesson pages

[`index.html`](../index.html) at the top of the repository links to a page in each day's folder. Each page is that day's `teach.sh`, step by step, with a simulated Pico beside it. The look is [the blog](https://blog.abcdevelopment.co.uk)'s.

**Don't edit the pages by hand.** They're made from the lessons, so change `teach.sh`, `README.md` or a script, then:

```bash
python3 web/build.py            # write the pages
python3 web/build.py --check    # are they up to date?
```

To see them, run `python3 -m http.server` at the top of the repository and open <http://localhost:8000>.

| File | What it's for |
|---|---|
| `build.py` | Makes the pages. `SIMULATOR` in it holds the few steps that differ in the browser |
| `circuits.json` | Each day's parts and wires |
| `lesson.js`, `lesson.css` | Next and Back, Run, and the layout |
| `theme/` | The blog's look, copied from dojo |
| `lessons.json` | The date and banner on each lesson's card |
| [`player/`](player/README.md) | **The simulated Pico: what it is, its licence, how to build it and how to use it on another page** |

The pages leave out two kinds of step: opening the guide, which is a link at the top, and committing your work.

## The blog's look

The sidebar, breadcrumb, fonts and colours are [the blog](https://blog.abcdevelopment.co.uk)'s. They live in `theme/`, a copy of the kit in [dojo](https://github.com/abuxton/dojo/tree/main/common/teach/assets), so **don't edit `theme/` here**. Change it in dojo, then:

```bash
python3 web/theme/blog_theme.py update                    # from dojo's main branch
python3 web/theme/blog_theme.py update --from ../dojo     # or from a clone beside this one
python3 web/build.py
```

`lesson.css` holds only what these pages add. Use the variables at the top of `theme/style.css` in it, not colours or fonts of its own, so the pages follow the blog in light and dark.

`lessons.json` has the month and the banner on each lesson's card. A new lesson gets its line when you build: the month it was first committed, and `live`. Change the status by hand to `draft` or `archived`.

## Putting them online

GitHub Pages serves the repository as it is, with no build. In the repository's settings, under Pages, choose **Deploy from a branch**, then `main` and `/ (root)`. The empty `.nojekyll` file tells GitHub not to process anything.
