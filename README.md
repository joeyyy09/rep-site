# Rep website

The landing page, exercise guides, workout plan and weight calculator for [Rep](https://github.com/joeyyy09/rep), a free Android gym app.

It's a static site built by one Python script with no dependencies.

```bash
python3 build.py
python3 -m http.server 8090 -d dist
```

## Deploy on Vercel

Import this repo and press Deploy: `vercel.json` has the settings. The site picks up its production domain for canonical links and the sitemap. To set the address yourself, add a `SITE_URL` environment variable and redeploy.

## Files

- `build.py`: page content and templates
- `src/`: styles, page script, fonts, and `rules.js` (the app's progression rules, used by the calculator)
- `media/`: tour video, poster, icon, share image
- `data/`: exercises and program from the app. Refresh with `python3 sync.py ../Rep`
