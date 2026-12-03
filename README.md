# Mingrui Wu's academic website

Static HTML on [GitHub Pages](https://mingrui-wu.github.io/). The homepage, WTM, OSI-Bench, and standalone Hero share `assets/js/analytics.js` with GA4 measurement ID **G-XWS6YPYC4Y**. No runtime dependencies, backend, or private credentials are required.

## Build and publish

GitHub Pages uses **GitHub Actions**, with `.github/workflows/pages.yml` building on `master`. The Python standard-library build copies public tracked files and inserts the shared loader into **every** `.html`/`.htm` document. Future pages are covered automatically, even if they have no loader in source. Duplicate loaders or page-specific Google tags fail the build. Scripts, tests, docs, and repository metadata are not published. HTML, CSS, media, and existing scripts otherwise stay unchanged.

```sh
python3 -m unittest discover -s tests
python3 scripts/build-site.py --output /tmp/academic-site-preview
python3 -m http.server 8000 --directory /tmp/academic-site-preview
```

The output directory must not already exist. Add new public files to Git before building. In repository **Settings → Pages**, the publishing source must be **GitHub Actions**. Deployment uses GitHub's built-in token and OIDC; do not add a custom token or any GA API secret.

## Analytics behavior

- One `gtag('config', ...)` supplies the automatic `page_view` per document load; no manual page view or SPA history hook is added because this site is not an SPA. Same-page anchors are navigation, not new screens.
- The Hero iframe does not initialize GA again. Opening its URL directly gets its own page view.
- One delegated handler records one specific custom event per link activation, including keyboard, Ctrl/Cmd-click, middle-click, and dynamically added links. It never cancels, delays, or rewrites navigation. A PDF is classified as `pdf_download`, not also `paper_click`.
- Parameters: `project`, `destination` (absolute URL), and `link_text` (visible text, at most 100 characters). WTM uses `wtm`, OSI uses `osi-bench`; other pages default to their first path segment, and the homepage to `home`. Put `data-project="my-project"` on a link or its enclosing publication row when attribution differs from the page.

| Event | Automatic classification |
| --- | --- |
| `paper_click` | arXiv, OpenReview, DOI, CVF, ACL Anthology |
| `pdf_download` | `.pdf` URLs, extensionless arXiv/OpenReview PDF URLs |
| `github_click` | GitHub repository paths; profile-only links are excluded |
| `demo_click` | Explicit `data-ga-event="demo_click"` on interactive demo links |
| `video_click` | YouTube, Vimeo, Bilibili, and MP4/WebM/MOV/M4V URLs |

For other paper/video hosts or demo URLs, mark the existing link explicitly:

```html
<a href="https://publisher.example/paper" data-ga-event="paper_click" data-project="my-project">Paper</a>
<a href="demo/" data-ga-event="demo_click">Demo</a>
```

The five event names above are the allowed overrides. Mail, non-HTTP links, ordinary section anchors, disabled links, and already-cancelled clicks are ignored. `pdf_download` means a link was activated, not proof that a download finished.

## Required GA4 dashboard settings

In **Admin → Data collection and modification → Data streams → Web**, select **G-XWS6YPYC4Y** and open **Enhanced measurement → settings**:

1. Keep **Page views → Page loads** on. Turn **Page changes based on browser history events** off: this static site uses section anchors, not virtual screens.
2. Turn **Outbound clicks** and **File downloads** off. Their automatic `click`/`file_download` events overlap with these custom events. Do not recreate the same custom events through GA's “Create events” or Google Tag Manager.
3. Other non-overlapping measurements, such as scroll and video engagement, may stay enabled. `video_click` measures following a link; `video_start`/`video_progress` measure playback and are different interactions.
4. Under **Admin → Data display → Custom definitions**, add event-scoped dimensions for `project`, `destination`, and `link_text` if you want to use these parameters in reports/explorations. Parameters can be inspected in Realtime/DebugView before this registration. Report dimensions can take 24–48 hours to become available.

These settings require GA4 Editor access and are not changed by deploying website code. Without disabling the overlapping settings, GA can record an additional automatic event for the same action.

## Verify in Realtime and DebugView

1. Open [GA4](https://analytics.google.com/), select the property for **G-XWS6YPYC4Y**, and open **Reports → Realtime**. Visit the homepage, WTM and OSI pages in a browser without an analytics blocker. Check `page_view` and the custom events after clicking their links.
2. For a personal debug session, open [Tag Assistant](https://tagassistant.google.com/), choose **Add domain**, enter `https://mingrui-wu.github.io/`, and connect. Use the browser window it opens to visit the homepage and project pages. Tag Assistant enables debug mode for your device; no site-wide debug flag is enabled in production. End the Tag Assistant session when finished.
3. In **Admin → Data display → DebugView**, select your debug device. Inspect the event name and `project`, `destination`, `link_text`; click one link once and expect one corresponding custom event. WTM's Paper PDF produces `pdf_download`; its arXiv link produces `paper_click`; Demo produces `demo_click`.
4. Browser DevTools → Network can show the one `gtag/js?id=G-XWS6YPYC4Y` loader and GA4 `/g/collect` requests with `tid=G-XWS6YPYC4Y`, `en=page_view`, or a custom event name. Requests can contain batched events. An accepted collection request proves browser submission, not visibility inside a GA account; confirm processing in Realtime/DebugView.

References: [Google tag setup](https://developers.google.com/tag-platform/gtagjs), [page-view deduplication](https://developers.google.com/analytics/devguides/collection/ga4/views), [Enhanced measurement](https://support.google.com/analytics/answer/9216061), [DebugView](https://support.google.com/analytics/answer/7201382), [custom dimensions](https://support.google.com/analytics/answer/14239696), [Pages workflows](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages).
