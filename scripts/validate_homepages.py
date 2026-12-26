"""Browser-free assertions for the two homepages. Run alongside validate_site.py."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parents[1]
GUIDES = "https://github.com/Openly-Useful/.github/blob/main/initiatives/"
REPOS = "https://github.com/Openly-Useful/"
STUDIO = {"gloat", "ui-refs", "cairvio", "citewire"}
SOURCE = {
    "citewire", "statusglance", "agent-workflow-swarms", "local-command-center",
    "operations-pulse", "linear-project-skills", "skill-feedback-engine",
    "distribution-control", "ui-refs",
}


class Home(HTMLParser):
    def __init__(self, file):
        super().__init__()
        self.current = []
        self.views = []
        self.defaults = []
        self.citation_links = []
        self.in_figure = False
        self.href = None
        self.headline = False
        self.titles, self.primary, self.links, self.ids, self.marks = [], [], [], set(), []
        self.feed((ROOT / file).read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            assert a["id"] not in self.ids, a["id"]
            self.ids.add(a["id"])
        if tag == "h1":
            self.headline = True
        if tag == "figure":
            self.in_figure = True
        if tag == "input" and a.get("type") == "radio":
            self.views.append(a["value"])
            if "checked" in a:
                self.defaults.append(a["value"])
        if tag == "a":
            self.href = a["href"]
            if a.get("aria-current") == "page":
                self.current.append(self.href)
            if self.in_figure:
                self.citation_links.append(self.href)
            self.links.append(self.href)
            if "action" in a.get("class", "").split():
                self.primary.append(self.href)
        if tag == "img":
            src = a["src"]
            assert "alt" in a and a.get("width") and a.get("height")
            assert src.startswith("/") and (ROOT / src[1:]).is_file(), src
            if src.startswith("/products/marks/") and src != "/products/marks/board.svg":
                slug = Path(src).stem
                assert self.href == GUIDES + slug + "/README.md", slug
                self.marks.append(slug)

    def handle_data(self, data):
        if self.headline:
            self.titles.append(data.strip())

    def handle_endtag(self, tag):
        if tag == "figure":
            self.in_figure = False
        if tag == "a":
            self.href = None
        if tag == "h1":
            self.headline = False


def main():
    studio = Home("studio.html")
    source = Home("open-source.html")
    for page, title, marks in [(studio, "Gloat", STUDIO), (source, "CiteWire", SOURCE)]:
        assert page.titles == [title]
        assert page.marks[0] == title.lower()
        assert set(page.marks) == marks and len(page.marks) == len(marks)
        assert GUIDES + "README.md" in page.links
        assert all(link[1:] in page.ids for link in page.links if link.startswith("#"))
        assert len(page.primary) == 1
        assert page.current == ["#top"]
        assert page.defaults == page.views[:1]
    assert studio.views == ["score", "record"]
    assert source.views == ["source", "markdown", "bibtex"]
    assert {"#projects", "#packages", "#ui-refs"}.issubset(source.links)
    assert source.citation_links == [
        "https://svr-sk818-web.cl.cam.ac.uk/keshav/papers/07/paper-reading.pdf"
    ]
    sample = urlsplit(studio.primary[0])
    assert (sample.scheme, sample.netloc, sample.path) == ("https", "gloatroom.com", "/demo")
    assert parse_qs(sample.query)["utm_campaign"] == ["commissioners"]
    assert source.primary == ["https://citewire.org/#start"]
    assert REPOS + "citewire" in source.links
    assert GUIDES + "developer-packages/README.md" in source.links
    guides = {link for link in studio.links + source.links if link.startswith(GUIDES)}
    assert len(guides) == 13
    print("Validated both featured products, linked artwork, anchors and 13 project guides")


if __name__ == "__main__":
    main()
