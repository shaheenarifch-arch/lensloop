"""Puts the LensLoop look on guides, blog posts, category pages and company pages.

Run from the repo root: python3 .github/scripts/exam_look.py
Safe to run again: pages that already have the look are skipped. New posts and the blog list from the blog bot get it
automatically (see .github/workflows/product-carousel.yml). Article text, links, search tags and addresses are not changed.
The header and footer are copied from index.html.
"""
import pathlib
import re

V = "20261230b"
MARK = "/assets/css/pages.css"
SKIP = re.compile(r"^(index\.html|google[0-9a-f]+\.html)$")
CHAMBELLI = re.compile(r'<div class="chambelli-store"[^>]*>.*?</div>|<script[^>]*chambelli\.getservices\.ai/widget\.js[^>]*></script>', re.S)
PHOTO = re.compile(r'<figure class="hero-image".*?</figure>', re.S)
SIZE = ('<div class="size" role="group" aria-label="Text size" hidden><span>Text size</span>'
        '<button type="button" aria-label="Normal text">E</button><button type="button" aria-label="Large text">E</button>'
        '<button type="button" aria-label="Largest text">E</button></div>')


# Photos for older guides that have none of their own (used only in the guides list).
SPARE = {
    "affordable-prescription-glasses-guide": "https://cdn.fytoo.com/images/product_spec/746850-01-1.png",
    "choose-lens-add-ons-without-overspending": "https://images.unsplash.com/photo-1476275466078-4007374efbbe?auto=format&amp;fit=crop&amp;w=800&amp;h=420&amp;q=70",
    "how-to-check-glasses-frame-fit": "https://eydology.com/cdn/shop/files/Eydology_Krista_Black_Rectangle_Glasses_1_640x640.webp?v=1788923175",
    "prescription-sunglasses-lens-options": "https://images.pexels.com/photos/5891808/pexels-photo-5891808.jpeg?auto=compress&amp;cs=tinysrgb&amp;w=800",
    "what-smart-glasses-are-good-for": "https://eydology.com/cdn/shop/files/RX-_-png_640x640.webp?v=1777456171",
}


def cut(s, a, b):
    i = s.index(a)
    return s[i:s.index(b, i) + len(b)]


def rooted(s):
    """Links copied from the home page must also work from /blog/ and other folders."""
    return re.sub(r'(href|src)="(?!https?:|/|#|mailto:|tel:)', r'\1="/', s).replace('href="#', 'href="/#')


home = pathlib.Path("index.html").read_text(encoding="utf-8")
HEADER = rooted(cut(home, '<header class="topbar">', "</header>"))
FOOTER = rooted(cut(home, "<footer>", "</footer>"))
HOME_CSS = re.search(r'<link rel="stylesheet" href="/assets/css/exam\.css[^>]*>', home).group(0)
HEAD = ('<link rel="preload" href="/assets/fonts/optician-sans.woff2" as="font" type="font/woff2" crossorigin>\n%s\n'
        '<link rel="stylesheet" href="/assets/css/pages.css?v=%s">\n<script defer src="/app.js?v=5"></script>\n'
        '<script defer src="/assets/js/read.js?v=%s"></script>\n</head>' % (HOME_CSS, V, V))


def plain(body):
    """Old pages carried their own styling on single elements. Hidden elements stay hidden."""
    return re.sub(r'\sstyle="([^"]*)"', lambda m: m.group(0) if re.search(r"display:\s*none|left:\s*-\d", m.group(1)) else "", body)


def posts(body):
    """The guides list: adds each guide's own photo when there is one."""
    i = body.index("All guides</h2>")
    ul = cut(body[i:], "<ul>", "</ul>")

    def photo(m):
        slug = m.group(1).split("/")[-1].replace(".html", "")
        page = pathlib.Path("blog/%s.html" % slug)
        pic = PHOTO.search(page.read_text(encoding="utf-8")) if page.exists() else None
        pic = re.search(r'<img[^>]*?src="([^"]+)"', pic.group(0)) if pic else None
        pic = pic.group(1) if pic else SPARE.get(slug)
        if not pic:
            return m.group(0)
        return '<li><a class="ph" href="%s" tabindex="-1" aria-hidden="true"><img src="%s" alt="%s" width="600" height="315" loading="lazy" decoding="async"></a><a href="%s">' % (
            m.group(1), pic, slug.replace("-", " "), m.group(1))
    new = re.sub(r'<li><a href="([^"]+)">', photo, ul).replace("<ul>", '<ul class="posts">', 1)
    new = re.sub(r"</a><br\s*/?>", "</a>", new)
    j = body.rindex("<h2", 0, i + 1)
    k = body.index(ul)
    return body[:j], body[j:k] + new, body[k + len(ul):]


def guide(body, name):
    body = re.sub(r"</?main[^>]*>|</?article[^>]*>", "", body)
    h = re.search(r'</h1>(?:\s*<p class="(?:gv-meta|lede)".*?</p>)*', body, re.S).end()
    top, rest = body[:h], body[h:]
    if name == "blog/index.html" and "All guides</h2>" in rest:
        intro, listing, after = posts(rest)
        return 'pg', '<article><div class="pg-head">%s</div><div class="guide-body simple">%s</div><div class="list-wrap">%s%s</div></article>' % (top, intro, listing, after)
    toc = re.search(r'<nav[^>]*class="toc".*?</nav>', rest, re.S)
    toc = toc.group(0) if toc else ""
    rest = rest.replace(toc, "", 1) if toc else rest
    photo = PHOTO.search(rest)
    if photo:
        rest = photo.group(0) + rest.replace(photo.group(0), "", 1)
    toc = "<details open><summary>On this page</summary>%s</details>" % toc if toc else ""
    side = '<div class="side">%s%s</div>' % (SIZE, toc)
    return "pg", '<article><div class="pg-head">%s</div><div class="guide-body">%s%s</div></article>' % (top, side, rest)


def convert(path):
    s = path.read_text(encoding="utf-8")
    low = s.lower()
    if MARK in s or 'http-equiv="refresh"' in low or "<h1" not in low:
        return False
    b = re.search(r"<body[^>]*>", s)
    head, page = s[:b.start()], s[b.end():s.rindex("</body>")]
    f = re.search(r"<footer.*?</footer>", page, re.S)
    old_footer = f.group(0) if f else ""
    if f:
        body, tail = page[:f.start()], page[f.end():]
    else:
        z = page.index("</main>") + 7
        body, tail = page[:z], page[z:]
    first = body.index("<h1")
    top = re.search(r"<header.*?</header>", body[:first], re.S)
    body = body.replace(top.group(0), "", 1) if top and "article-header" not in top.group(0) else body
    store = CHAMBELLI.search(body) or CHAMBELLI.search(tail)
    store = re.search(r"<script.*?</script>", store.group(0), re.S).group(0) if store else ""
    body, tail = CHAMBELLI.sub("", body), CHAMBELLI.sub("", tail)
    styles = re.compile(r"<style[^>]*>.*?</style>\s*", re.S)
    head, body, tail = styles.sub("", head), plain(styles.sub("", body)), styles.sub("", tail)
    head = re.sub(r'<link[^>]*(?:styles\.css|fonts\.googleapis|fonts\.gstatic)[^>]*>\s*', "", head)
    head = re.sub(r'<script[^>]*app\.js[^>]*></script>\s*', "", head)
    body = re.sub(r'<script[^>]*app\.js[^>]*></script>\s*', "", body)
    tail = re.sub(r'<script[^>]*app\.js[^>]*></script>\s*', "", tail)
    tail = re.sub(r'(<!-- gs-powered-by -->\s*)?<div class="gs-powered-by".*?</div>', "", tail, flags=re.S)
    if 'class="page-head"' in body:
        kind, main = "pg cat", re.sub(r"</?main[^>]*>", "", body)
        main = main.replace('<div class="wrap article-layout">', '<div class="wrap article-layout">', 1)
    else:
        kind, main = guide(body, path.as_posix())
    news = ""
    if "<form" in old_footer:
        news = '<section class="news" aria-label="Newsletter">' + cut(old_footer, '<div class="fs-nl-wrap">', "</form>") + "</div></section>\n"
    store = '<div class="chambelli-store">%s</div>\n' % store if store else ""
    path.write_text(head.replace("</head>", HEAD, 1) + '<body class="%s">\n<a class="skip" href="#main">Skip to content</a>\n' % kind + HEADER
                    + '\n<main id="main">' + main + "</main>\n" + store + news + FOOTER + tail + "</body>\n</html>\n", encoding="utf-8")
    return True


if __name__ == "__main__":
    done = 0
    for p in sorted(pathlib.Path(".").rglob("*.html")):
        if SKIP.match(p.as_posix()) or any(part.startswith(".") for part in p.parts):
            continue
        try:
            done += convert(p)
        except Exception as e:  # leave a page it cannot read exactly as it was
            print("::warning::left as it was:", p, "-", repr(e))
    print("pages given the LensLoop look:", done)
