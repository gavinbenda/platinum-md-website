# pmd-website

> Public facing website for Platinum-MD

It's a plain static page, everything is in `site/`. There's nothing to install or build.

```bash
# view it at localhost:3000
$ npm run dev

# run the tests for the download links
$ npm test

# update the built-in download links to the newest release
$ npm run links

# publish site/ to platinum-md.app (commit first)
$ npm run deploy
```

## Changing the CSS or JavaScript

Bump the `?v=` number on `style.css` or `downloads.js` in `index.html`, otherwise people who have been before can get the new page with the old styles.

## Download links

The page asks GitHub for the newest release when it loads, so there's no need to update the site for each version. If it can't reach GitHub it uses the links in `index.html`, so run `npm run links` now and then to keep those fresh.

- Alphas and betas are used until there's a stable v2, then only stable releases are.
- It finds installers by how the file name ends, e.g. `-mac-apple-silicon.dmg`. If those names change, update `INSTALLERS` in `site/downloads.js`.

## App pictures

The app pictures in `site/img` (`app`, `files`, `disc`, `progress` and `og.png`) are redrawn from the app's code. They should be swapped for real screenshots.

The background at the top (the `hero` files, `hero-phone` for phones) is rendered in Blender from `scripts/hero-background.py`, then `scripts/hero-grade.py` adds the gradient and glow.
