"""Check the real practice UI for B1 chart, ink and shared table/tutor layout."""

import os
import re
from pathlib import Path
from threading import Thread
from urllib.parse import parse_qsl, quote, urlencode, urlsplit

import pytest
from werkzeug.security import generate_password_hash
from werkzeug.serving import make_server

playwright = pytest.importorskip("playwright.sync_api")
SKILLS = ("vh_數學B1_LinearFunction", "vh_數學B2_AngleMeasurementAndConversion")


@pytest.fixture(scope="module")
def landscape_server():
    from app import create_app
    from models import SkillInfo, SkillCurriculum, User, db

    app = create_app()
    with app.app_context():
        for skill, title in zip(SKILLS, ("線型函數", "角的度量與換算")):
            db.session.add(SkillInfo(skill_id=skill, skill_en_name=skill,
                                     skill_ch_name=title, category="fixture", description="fixture",
                                     gemini_prompt="fixture", is_active=True))
            db.session.flush()
            db.session.add(SkillCurriculum(skill_id=skill, curriculum="vocational", grade=10,
                                           volume=skill.split("_")[1], chapter="fixture",
                                           section="fixture", display_order=1))
        db.session.add(User(username="landscape_fixture", password_hash=generate_password_hash("fixture-only"),
                            role="student", curriculum_code="vocational"))
        db.session.commit()
    server = make_server("127.0.0.1", 0, app, threaded=True)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=3)


def open_question(page, base, skill, component):
    def pin_question(route):
        url = urlsplit(route.request.url)
        query = dict(parse_qsl(url.query))
        query.update(component_id=component, gen_seed="7", resume="0")
        route.continue_(url=url._replace(query=urlencode(query)).geturl())

    pattern = "**/get_next_question?*"
    page.route(pattern, pin_question)
    try:
        with page.expect_response(lambda r: "/get_next_question?" in r.url) as request:
            page.goto(f"{base}/practice/{quote(skill)}", wait_until="domcontentloaded")
        response = request.value
        assert response.ok
        data = response.json()
        assert data["component_id"] == component
        return data
    finally:
        page.unroute(pattern, pin_question)


@pytest.mark.parametrize("width,height", [(1024, 768), (1194, 834)])
def test_b1_landscape_chart_ink_table_and_tutor(landscape_server, width, height, tmp_path):
    with playwright.sync_playwright() as pw:
        executable = os.environ.get("PLAYWRIGHT_CHROMIUM_EXECUTABLE")
        if not executable and not Path(pw.chromium.executable_path).exists():
            pytest.skip("Install Playwright Chromium or set PLAYWRIGHT_CHROMIUM_EXECUTABLE")
        with pw.chromium.launch(executable_path=executable, args=["--disable-dev-shm-usage"]) as browser:
            device = pw.devices["iPad (gen 7) landscape"]
            ctx = browser.new_context(viewport={"width": width, "height": height},
                                      screen={"width": width, "height": height}, device_scale_factor=2,
                                      is_mobile=True, has_touch=True, user_agent=device["user_agent"])
            ctx.set_default_timeout(10000)
            mathjax_home = os.environ.get("TEST_MATHJAX_ES5_DIR")
            if mathjax_home:
                def mathjax_local(route):
                    flat = route.request.url.split("/es5/", 1)[1].split("?", 1)[0]
                    route.fulfill(path=Path(mathjax_home, flat))

                ctx.route(re.compile(r"https://cdn\.jsdelivr\.net/npm/mathjax@3/es5/"), mathjax_local)
            login = ctx.request.post(landscape_server + "/login", max_redirects=0,
                                     form=dict(username="landscape_fixture", password="fixture-only", role="student"))
            assert login.status in (302, 303)
            page = ctx.new_page()
            page.add_init_script("""(() => {
                window.backgroundLabels = [];
                const original = CanvasRenderingContext2D.prototype.fillText;
                CanvasRenderingContext2D.prototype.fillText = function(t, x, y, ...rest) {
                    if (this.canvas.id === 'drawing-background-canvas') {
                        window.backgroundLabels.push([String(t), x, y]);
                    }
                    return original.call(this, t, x, y, ...rest);
                };
            })()""")

            for component in ("src_4425", "src_4445"):
                data = open_question(page, landscape_server, SKILLS[0], component)
                expected = ["時間（分鐘）", "費用（元）"]
                for point in data["visual_spec"]["breakpoints"]:
                    expected.extend([str(point["x"]), str(point["y"])])
                page.wait_for_function("want => want.every(s => backgroundLabels.some(e => e[0] === s))",
                                       arg=expected)
                assert page.locator("#question-text").get_by_text("通話費", exact=False).is_visible()
                assert page.evaluate("innerWidth") == width
                assert page.evaluate("""() => {
                    const slider = document.getElementById('pen-width');
                    const clip = slider.closest('.scratchpad-tools-primary').getBoundingClientRect();
                    const r = slider.getBoundingClientRect();
                    return r.width >= 44 && r.left >= clip.left - 1 && r.right <= clip.right + 1
                        && document.elementFromPoint(r.right - 4, r.y + r.height/2) === slider;
                }""")
                page.screenshot(path=tmp_path / f"phone_{component}.png")

            # Send a touch stroke and check undo and redo against actual ink pixels.
            ink = page.locator("#handwriting-canvas")
            box = ink.bounding_box()
            ptr = ctx.new_cdp_session(page)
            x, y = box["x"] + 60, box["y"] + 40
            ptr.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x, "y": y}]})
            for i in range(1, 7):
                ptr.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": x+i*9, "y": y+i*2}]})
            ptr.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
            ptr.detach()
            ink_check = """() => {
                const c = document.getElementById('handwriting-canvas');
                const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
                for (let i = 0; i < d.length; i += 4) if (d[i+3] > 96 && d[i] < 120) return true;
                return false;
            }"""
            page.wait_for_function(ink_check)
            page.locator("#undo-button").tap()
            page.wait_for_function("() => !(" + ink_check + ")()")
            page.locator("#redo-button").tap()
            page.wait_for_function(ink_check)

            page.route("**/chat_ai", lambda route: route.fulfill(json={"reply": r"先看費用軸，例如 $\frac{30}{2}=15$。"}))
            page.locator("#chat-input").fill("怎麼讀這張圖？")
            page.locator("#chat-send-button").tap()
            page.locator("#chat-history").get_by_text("先看費用軸", exact=False).wait_for()
            page.locator("#chat-history mjx-container").first.wait_for()

            open_question(page, landscape_server, SKILLS[1], "src_11616")
            hint = page.get_by_text("↔ 左右滑動查看完整表格")
            hint.wait_for()
            wrapper = page.locator(".math-table-scroll-wrap")
            assert page.evaluate("document.documentElement.scrollWidth") == width
            assert wrapper.get_attribute("aria-describedby") == "question-table-scroll-hint"
            assert wrapper.locator("mjx-container").count() >= 10
            fields = wrapper.locator("math-field")
            assert fields.count() == 7
            fields.first.tap()
            page.get_by_role("button", name="7", exact=True).tap()
            playwright.expect(fields.first).to_have_js_property("value", "7")
            assert page.evaluate("document.documentElement.scrollWidth") == width
            page.get_by_text("收合", exact=False).first.tap()
            page.screenshot(path=tmp_path / "table_start.png")
            box = wrapper.bounding_box()
            ptr = ctx.new_cdp_session(page)
            for _ in range(3):
                x, y = box["x"] + box["width"] - 24, box["y"] + 28
                ptr.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x, "y": y}]})
                for i in range(1, 10):
                    px = x - i*(box["width"] - 58)/9
                    ptr.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": px, "y": y}]})
                ptr.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
            ptr.detach()
            page.wait_for_function("""() => {
                const e = document.querySelector('.math-table-scroll-wrap');
                return e.scrollLeft >= e.scrollWidth-e.clientWidth-3;
            }""")
            assert hint.is_visible()
            page.screenshot(path=tmp_path / "table_end.png")
            # Replacing the question must remove the overflow affordance and old observer.
            open_question(page, landscape_server, SKILLS[0], "src_4425")
            assert not hint.is_visible()
