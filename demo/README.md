# MARKETPULSE public dashboard
Open index.html locally, or serve the directory using `python -m http.server 8000 --directory demo`. No API keys, private data, dependencies or installation required. Select seller comparison periods, regional metrics, all-approval review capacity and model metrics. Numbers come from the published v1.0.0 executive brief, model card and audit. In particular, seller review slots and order review slots are separate populations, and unknown order outcomes remain unconfirmed rather than inferred. All controls select published aggregate records; the demo is not a live marketplace feed.

Data adaptations and visual content are under CC BY-NC-SA 4.0 as described in ../NOTICE.md. Original implementation software is MIT. No raw records, private model, Power BI screenshots or native reports are included.

Run `node --test tests/demo.test.cjs` from the repository root.
