# Hardik Pajiala: portfolio

[![check](https://github.com/pajiala99/pajiala99.github.io/actions/workflows/check.yml/badge.svg)](https://github.com/pajiala99/pajiala99.github.io/actions/workflows/check.yml)

Live at **https://pajiala99.github.io** · [Résumé (PDF)](https://pajiala99.github.io/assets/Hardik-Pajiala-Resume.pdf) · [LinkedIn](https://linkedin.com/in/hardik-pajiala)

My work in one hand-written page: `index.html`, with no framework and no build step. A landing page leads to About,
Skills, Projects, Experience and Contact, one page at a time. Each of the 14 projects opens as problem → what I built →
results → what I learned. A guide character, Kurapika, answers questions, but only from my record. The theme is a fan
homage to *Hunter × Hunter*; every illustration is original.

## Run a model in your browser

Two models run on the visitor's own machine, with no server behind them:

- **[Sign-language recognition](https://pajiala99.github.io/#demo-isl)**: the 315-word Transformer from
  [ishara](https://github.com/pajiala99/ishara), exported to ONNX and run with onnxruntime-web. MediaPipe's JavaScript
  tasks track the body and hands, on held-out test clips or on your webcam, and the video never leaves the device.
  `assets/isl/isl.js` is a copy of that repository's `web/isl.js`, where the parity checks against Python live.
- **[Cricket win probability](https://pajiala99.github.io/#demo-cricket)**: the real-data model from
  [cricket-winprob-lakehouse](https://github.com/pajiala99/cricket-winprob-lakehouse). Spark scored 39,920 chase states
  in advance into `assets/cricket/winprob_grid.json`, and the sliders look them up.

## Link to a project

Every project has its own address, `https://pajiala99.github.io/#project-<name>`:

[`safetrail`](https://pajiala99.github.io/#project-safetrail) ·
[`raseed`](https://pajiala99.github.io/#project-raseed) ·
[`cricket`](https://pajiala99.github.io/#project-cricket) ·
[`foodbridge`](https://pajiala99.github.io/#project-foodbridge) ·
[`pramaan`](https://pajiala99.github.io/#project-pramaan) ·
[`isl`](https://pajiala99.github.io/#project-isl) ·
[`smriti`](https://pajiala99.github.io/#project-smriti) ·
[`maryada`](https://pajiala99.github.io/#project-maryada) ·
[`parchi`](https://pajiala99.github.io/#project-parchi) ·
[`timetable`](https://pajiala99.github.io/#project-timetable) ·
[`jagah`](https://pajiala99.github.io/#project-jagah) ·
[`ecom`](https://pajiala99.github.io/#project-ecom) ·
[`malaria`](https://pajiala99.github.io/#project-malaria) ·
[`lostfound`](https://pajiala99.github.io/#project-lostfound)

## Work on it

```bash
python3 -m http.server                  # then open http://localhost:8000
python3 tools/check_site.py --links     # run before pushing
```

Opening `index.html` as a file works too, except for the two live demos, which fetch their model files.

The check runs on every push. It parses the script, looks for missing pictures and buttons that open a project the page
doesn't have, validates the structured data, and makes sure the public résumé is one page with no phone number on it.
It also asks the guide the questions a recruiter would, and every project by name, and fails if an answer doesn't fit.
`--links` also opens every outside link.
