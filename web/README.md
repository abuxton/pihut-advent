# The lesson pages

[`index.html`](../index.html) at the top of the repository links to a page in each day's folder. Each page is that day's `teach.sh`, step by step, with a simulated Pico beside it. The look is the [dojo](https://github.com/abuxton/dojo)'s.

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
| `style.css` | A copy of the dojo's stylesheet |
| [`player/`](player/README.md) | **The simulated Pico: what it is, its licence, how to build it and how to use it on another page** |

The pages leave out two kinds of step: opening the guide, which is a link at the top, and committing your work.

## Putting them online

GitHub Pages serves the repository as it is, with no build. In the repository's settings, under Pages, choose **Deploy from a branch**, then `main` and `/ (root)`. The empty `.nojekyll` file tells GitHub not to process anything.
