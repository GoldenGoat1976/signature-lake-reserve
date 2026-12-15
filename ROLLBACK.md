# Launch and rollback: new home page

The site is a static build. `build.py` writes every page; GitHub Pages serves the `main` branch at
https://www.signaturelake-reserve.com/.

## What changed in `seo-launch-readiness`

- The Dec 4 redesign is now the home page (`/`). Its body is `_source/home.html`; `build.py` adds the head
  (title, description, canonical, robots, Open Graph, X/Twitter, WebSite + LodgingBusiness JSON-LD).
- `/preview/` is rebuilt from the same source, `noindex`, for partner review.
- Design files moved out of `/preview/`: `css/home.css` (inlined into the page at build), `js/home.js`, `fonts/`.
- WebP copies sit beside the home page's JPGs; JPGs stay as the fallback.
- The house pages, lake, location, gallery, FAQ, sitemap and robots.txt are unchanged.

## Going live (only with the owner's approval)

```bash
git checkout main
git merge --no-ff seo-launch-readiness
python3 build.py --live          # needs Pillow; rebuilds every page
git checkout -- favicon.ico apple-touch-icon.png   # Pillow versions re-encode these; keep the originals
git add -A && git commit -m "Build" && git push
```

GitHub Pages publishes in 1 to 2 minutes. Then:

1. Open https://www.signaturelake-reserve.com/ on a phone and a laptop. Click both Book buttons.
2. In Google Search Console, inspect `/` and request indexing.
3. Test the page in https://search.google.com/test/rich-results.

## Rolling back the home page (about 2 minutes)

Quickest, with no git history changes. This rebuilds the pre-December home page while keeping every other fix:

```bash
python3 build.py --live --classic-home
git add index.html sitemap.xml && git commit -m "Roll back to the classic home page" && git push
```

To undo the whole launch instead:

```bash
git revert -m 1 <merge-commit-sha>
git push
```

The rollback for the hosting itself (back to the old Guesty-built site) is in `DNS-ROLLBACK.txt`.

## Analytics

Nothing loads until a Google Analytics 4 measurement ID is set in `build.py` (`GA4_ID = "G-..."`) and the site is
rebuilt. Then these events are sent from the home page:

| Event | When |
|---|---|
| `book_sunrise_click` | A Book Sunrise / See dates button is clicked (house section, dates section, mobile bar) |
| `book_sunset_click` | Same, for Sunset |
| `book_both_inquiry` | "Ask about booking both homes" or "Ask a question or book both" |
| `check_dates_click` | The Check dates button in the top bar |
| `phone_click` | The phone number in the footer |
| `lake_interaction` | First use of the 3D lake: slider, marker, drag, keys or pause (once per visit) |

Each event carries `placement` (where on the page) and `link_url`.

`booking_completed` is not tracked. Bookings finish on Guesty's own site
(signaturelakereserve.guestybookings.com), so this site never sees a confirmation. The GA4 tag is set up with
cross-domain linking to that domain. If Guesty's booking engine lets you add the same GA4 ID, its purchase events
will join the same visit. Check that in Guesty settings before reporting any booking numbers. A booking click is
not a booking.
