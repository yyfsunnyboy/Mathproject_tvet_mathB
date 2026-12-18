from html.parser import HTMLParser
from urllib.parse import parse_qs, urlsplit

import pytest


class BreadcrumbParser(HTMLParser):
    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.nav = False
        self.links = []
        self.link = None
        self.feed(html)

    def handle_starttag(self, name, attrs):
        attrs = dict(attrs)
        if name == "nav":
            self.nav = attrs.get("aria-label") == "學習路徑"
        if self.nav and name == "a":
            self.link = [attrs["href"], attrs.get("aria-current"), ""]

    def handle_endtag(self, name):
        if name == "nav":
            self.nav = False
        if name == "a" and self.link is not None:
            self.links.append(tuple(self.link))
            self.link = None

    def handle_data(self, data):
        if self.link is not None:
            self.link[2] += data.strip()


@pytest.fixture
def client(tmp_path, monkeypatch):
    from app import create_app
    from config import Config
    from models import SkillCurriculum, SkillInfo, User, db

    uri = f"sqlite:///{(tmp_path / 'crumbs.db').as_posix()}"
    monkeypatch.setattr(Config, "SQLALCHEMY_DATABASE_URI", uri)
    monkeypatch.setenv("MATHPROJECT_DATABASE_URI", uri)
    monkeypatch.setenv("SECRET_KEY", "isolated-practice-breadcrumbs-not-for-production")
    monkeypatch.setenv("SEED_DB_ONLY", "1")
    app = create_app(production=True)
    app.config.update(TESTING=True, SESSION_COOKIE_SECURE=False)
    with app.app_context():
        user = User(username="crumb_qa", password_hash="unused", role="student", curriculum_code="general")
        db.session.add(user)
        for sid, label, curriculum, volume, chapters in (
            ("crumb_general", "正弦定理", "general", "數學2", ("單元10 直角三角形", "單元12 三角比的性質")),
            ("crumb_vocational", "餘式定理", "vocational", "數學B1", ("3 多項式",)),
            ("crumb_junior", "一次式", "junior_high", "數學1上", ("2 代數",)),
        ):
            db.session.add(SkillInfo(skill_id=sid, skill_en_name=sid, skill_ch_name=label,
                                     category="qa", description="qa", gemini_prompt="qa", is_active=True))
            for chapter in chapters:
                db.session.add(SkillCurriculum(skill_id=sid, curriculum=curriculum, grade=10,
                                               volume=volume, chapter=chapter, section="1"))
        db.session.commit()
        uid = user.id
    client = app.test_client()
    with client.session_transaction() as auth:
        auth.update(_user_id=str(uid), _fresh=True, current_curriculum="general")
    return client


def read(response, status=200):
    assert response.status_code == status
    return BreadcrumbParser(response.get_data(as_text=True)).links


@pytest.mark.parametrize("sid,curriculum,volume,chapter,labels", [
    ("crumb_general", "general", "數學2", "單元12 三角比的性質", ("普高", "正弦定理")),
    ("crumb_vocational", "vocational", "數學B1", "3 多項式", ("技高", "餘式定理")),
    ("crumb_junior", "junior_high", "數學1上", "2 代數", ("國中", "一次式")),
])
def test_skill_catalog_links_are_clickable(client, sid, curriculum, volume, chapter, labels):
    query = dict(view="curriculum", curriculum=curriculum, volume=volume, chapter=chapter)
    listing = client.get("/dashboard", query_string=query)
    assert listing.status_code == 200
    assert "nav_chapter=" in listing.get_data(as_text=True)
    page = client.get("/practice/" + sid, query_string={
        "nav_" + key: value for key, value in query.items() if key != "view"})
    html = page.get_data(as_text=True)
    # Desktop uses named grid cells. The breadcrumb must be part of the header,
    # not a separate child that auto-places after the scratchpad.
    header = html.index('<div class="practice-header-block">')
    crumb = html.index('<nav class="practice-breadcrumbs"')
    title = html.index('id="skill-title"', header)
    assert header < crumb < title
    assert html.count('<nav class="practice-breadcrumbs"') == 1
    links = read(page)
    assert [label for _, _, label in links] == [labels[0], volume, chapter, labels[1]]
    assert [mark for _, mark, _ in links] == [None, None, None, "page"]
    assert all(client.get(href).status_code == 200 for href, _, _ in links)
    assert parse_qs(urlsplit(links[2][0]).query)["chapter"] == [chapter]


def test_ambiguous_link_does_not_guess_chapter(client):
    result = client.get("/practice/crumb_general", query_string=dict(
        nav_curriculum="general", nav_volume="數學2", nav_chapter="不存在的單元"))
    assert [label for _, _, label in read(result)] == ["普高", "數學2", "正弦定理"]


def test_adaptive_and_legacy_share_catalog_links(client):
    adaptive = read(client.get("/adaptive_practice", query_string=dict(
        mode="chapter", curriculum="vocational", volume="數學B1", chapter_id=3)))
    assert [label for _, _, label in adaptive] == ["技高", "數學B1", "3 多項式", "適性練習"]
    legacy = client.get("/chapter-self-practice", query_string=dict(volume="數學B1", chapter="3"))
    assert [label for _, _, label in read(legacy, legacy.status_code)] == [
        "技高", "數學B1", "3 多項式", "本章自我評量"]
