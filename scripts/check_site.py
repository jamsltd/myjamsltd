"""Dependency-free validation of a built MyJAMS site; never makes network writes."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit
import sys
import xml.etree.ElementTree as ET

ORIGIN = "https://myjamsltd.netlify.app"
EXCLUDED = (
    "/categories/", "/tags/", "/blog/installation/",
    "/blog/simple-blog-post-1/", "/thank-you/", "/404", "/404.html",
)


class Page(HTMLParser):
    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.ids, self.links, self.assets, self.meta = set(), [], [], {}
        self.canonicals, self.title, self._in_title = [], "", False
        self.media_errors = []
        self.service_blocks, self.step_art = 0, 0
        self.feed(html)

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        if tag == "title":
            self._in_title = True
        if tag == "meta":
            self.meta[attrs.get("name") or attrs.get("property")] = attrs.get("content", "")
        if tag == "a" and attrs.get("href"):
            self.links.append(attrs["href"])
        if tag == "link" and attrs.get("rel") == "canonical":
            self.canonicals.append(attrs.get("href", ""))
        elif tag == "link" and attrs.get("href"):
            self.assets.append(attrs["href"])
        if tag in ("img", "script", "source") and attrs.get("src"):
            self.assets.append(attrs["src"])
        if tag == "video":
            if attrs.get("poster"):
                self.assets.append(attrs["poster"])
            else:
                self.media_errors.append("video without poster")
            if not attrs.get("aria-label"):
                self.media_errors.append("video without aria-label")
            if "data-ambient-video" in attrs and not all(
                    key in attrs for key in ("muted", "loop", "playsinline", "autoplay")):
                self.media_errors.append("ambient video must be a muted, looping inline autoplay")
            if "autoplay" not in attrs and "controls" not in attrs:
                self.media_errors.append("non-looping video needs controls")
        if tag == "img" and not (attrs.get("alt") or "").strip() and attrs.get("aria-hidden") != "true" and "alt" not in attrs:
            self.media_errors.append(f"image without alt: {attrs.get('src', '')}")
        classes = (attrs.get("class") or "").split()
        if tag == "div" and "service-block" in classes:
            self.service_blocks += 1
        if tag == "svg" and "step-art-svg" in classes:
            if attrs.get("aria-hidden") == "true":
                self.step_art += 1
            else:
                self.media_errors.append("step illustration must be aria-hidden")
        if tag == "img" and attrs.get("srcset"):
            self.assets.extend(value.strip().split()[0] for value in attrs["srcset"].split(","))

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_title:
            self.title += data


def step_art_errors(page):
    """Each "how it works" step needs its own decorative illustration."""
    if page.service_blocks < 3 or page.step_art != page.service_blocks:
        return [f"{page.step_art} step illustration(s) for {page.service_blocks} step(s)"]
    return []


def metadata_errors(page):
    errors = []
    if not page.title.strip():
        errors.append("missing title")
    if len(page.canonicals) != 1 or not page.canonicals[0].startswith(ORIGIN + "/"):
        errors.append("canonical must be one absolute production URL")
    for key in ("description", "og:title", "og:description", "og:url", "og:type",
                "og:image", "og:image:alt", "twitter:card", "twitter:title",
                "twitter:description", "twitter:image", "twitter:image:alt"):
        if not page.meta.get(key):
            errors.append(f"missing {key}")
    for key in ("og:url", "og:image", "twitter:image"):
        if not page.meta.get(key, "").startswith(ORIGIN + "/"):
            errors.append(f"{key} must be an absolute production URL")
    if page.canonicals and page.meta.get("og:url") != page.canonicals[0]:
        errors.append("og:url differs from canonical")
    for href in page.links:
        parts = urlsplit(href)
        if parts.hostname in ("www.facebook.com", "x.com", "www.linkedin.com", "wa.me") or parts.scheme == "mailto":
            query = parse_qs(parts.query)
            for key in ("u", "url", "body"):
                for target in query.get(key, []):
                    if not target.startswith(ORIGIN + "/"):
                        errors.append(f"relative/non-production share target: {target}")
    return errors


def destination(root, source, href):
    parts = urlsplit(href)
    if parts.scheme and parts.scheme not in ("http", "https"):
        return None
    if parts.netloc and parts.hostname not in ("myjamsltd.netlify.app", "localhost", "127.0.0.1"):
        return None
    if not parts.path:
        return source
    path = unquote(parts.path)
    target = (root / path.lstrip("/")) if path.startswith("/") else (source.parent / path)
    if target.is_dir():
        return target / "index.html"
    if target.exists():
        return target
    if not target.suffix:
        return target / "index.html"
    return target


def check(root):
    root = Path(root).resolve()
    errors = []
    pages = {path: Page(path.read_text()) for path in root.rglob("*.html")}
    if not pages:
        return ["no built HTML found"]
    titles = {}
    for path, page in pages.items():
        label = str(path.relative_to(root))
        errors.extend(f"{label}: {error}" for error in metadata_errors(page))
        errors.extend(f"{label}: {error}" for error in page.media_errors)
        if page.title in titles:
            errors.append(f"{label}: duplicate title also on {titles[page.title]}")
        titles[page.title] = label
        for href in page.links + page.assets + [page.meta.get("og:image", "")]:
            target = destination(root, path, href)
            if target is None:
                continue
            if not target.is_file():
                errors.append(f"{label}: missing destination {href}")
                continue
            fragment = unquote(urlsplit(href).fragment)
            if fragment and target in pages and fragment not in pages[target].ids:
                errors.append(f"{label}: missing fragment {href}")
        if any("obirobotics.com" in link or "/author/myjams-team" in link for link in page.links):
            errors.append(f"{label}: known broken author/Obi link remains")
    home = pages.get(root / "index.html")
    if home:
        html = (root / "index.html").read_text()
        for text in ("Virtual musicians that follow your timing.", "In development",
                     "£25,000 R&amp;D award", "Initial commercial hypothesis",
                     "Discuss investment"):
            if text not in html:
                errors.append(f"homepage: missing {text}")
        errors.extend(f"homepage: {error}" for error in step_art_errors(home))
        if "Met us at the ICC" in html or "21 October 2026" in html:
            errors.append("homepage: expired ICC promotion remains")
        if "£250" in html:
            errors.append("homepage: private fundraising amount exposed")
    sitemap = root / "sitemap.xml"
    if not sitemap.exists():
        errors.append("missing sitemap.xml")
    else:
        urls = [element.text for element in ET.parse(sitemap).iter()
                if element.tag.endswith("}loc")]
        for url in urls:
            if not url.startswith(ORIGIN + "/"):
                errors.append(f"sitemap: non-production URL {url}")
            if urlsplit(url).path in EXCLUDED:
                errors.append(f"sitemap: unintended route {url}")
    for route in EXCLUDED[:4]:
        if (root / route.lstrip("/") / "index.html").exists():
            errors.append(f"unintended rendered route {route}")
    thank_you = pages.get(root / "thank-you/index.html")
    if thank_you and "noindex" not in thank_you.meta.get("robots", ""):
        errors.append("confirmation page is not noindex")
    print(f"Checked {len(pages)} HTML pages, metadata, share URLs, internal links/assets and sitemap.")
    return errors


if __name__ == "__main__":
    failures = check(sys.argv[1] if len(sys.argv) > 1 else "public")
    for failure in failures:
        print(f"FAIL: {failure}")
    print(f"{len(failures)} failure(s)")
    raise SystemExit(bool(failures))
