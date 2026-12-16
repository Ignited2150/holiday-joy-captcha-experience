# holiday-joy-captcha-experience

An interactive holiday card from Ignited, styled like a captcha check.

1. **"I'm not a robot":** tick the box and the snowman comes to life: he waves both arms, bobs his head and wiggles in a puff of snow.
2. **"Select all images of things that bring you joy":** pick tiles, then press **Verify**.
   Picking a stressful one (shoveling snow, holiday traffic or the long line) brings up *"A little more joy, a little less chaos!"*. **Try again** returns to the picker with those tiles cleared.
3. **Final card:** "Wishing you more of what brings you joy." with a **Play again** button.

It has separate desktop and phone layouts, each matching its design, and scales to fit any screen.

## Run it

Open `index.html` in a browser. It needs no server or install. Fonts (Poppins and Zilla Slab) load from Google Fonts.

## Put it on your website

Run:

```bash
python3 build.py
```

This makes two things in `dist/`:

- `holiday-joy-website.zip`: a `holiday-joy` folder with `index.html`, the images it uses and `HOW-TO-UPLOAD.txt`. Upload the folder to any web host and visit `/holiday-joy/`. The guide also shows how to embed it in an existing page with an iframe.
- `ignited-holiday-standalone.html`: the same page as one file with every image inlined, handy for emailing or quick hosting.

It's a static page: no server code, database or install needed.

## Files

- `index.html`: the whole experience (markup, CSS and JavaScript).
- `assets/`: illustrations cut from the design mockups, with transparent backgrounds. The snowman is split into layers (`snow-body`, `snow-head`, `snow-arm-l`, `snow-arm-r`, `snow-lines`, `snow-front`) so he can be animated; `snowman.png` is the whole figure.
- `tools/HOW-TO-UPLOAD.txt`: the upload guide packed into the website zip.
- `tools/extract_assets.py`: recreates `assets/` from the desktop mockups (`python3 tools/extract_assets.py DESIGN_DIR`).
