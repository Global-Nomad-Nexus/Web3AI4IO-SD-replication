"""Offline browser checks for the Web3AI4IO Space.

Run from a checkout after installing Playwright and its Chromium browser:
    python3 hub/explorer-source/ui_check.py hub/space/index.html --dataset hub/dataset

The HTML may also be an already downloaded Space file. CHROME_BIN optionally
selects an installed browser. No service credentials or live URLs are needed.
"""
import argparse
from collections import Counter
import csv
import hashlib
import io
import json
import math
import os
from pathlib import Path
import re
from urllib.parse import parse_qsl, urlsplit

from playwright.sync_api import sync_playwright

HUB = Path(__file__).resolve().parent.parent
# Fulfilled in memory, including every reload. No server listens on this address.
URL = "http://127.0.0.1/index.html"
MODES = [1, 2, 2, 3, 5, 5]
OPTIONS = {(3, 0): 3, (3, 1): 2, (4, 0): 3, (4, 1): 2, (4, 2): 2,
           (6, 0): 3, (6, 3): 2}
PLATFORMS = ["pump.fun", "clanker", "four.meme"]
CHAINS = ["Solana", "Base", "BSC"]


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def reference_data(folder):
    """Recompute numeric export cells from source rows, independent of the JS."""
    def read(name):
        with (folder / name).open(encoding="utf-8-sig", newline="") as stream:
            return list(csv.DictReader(stream))

    def select(rows, platform):
        return [r for r in rows if r["platform"] == platform]

    def hourly(event_rows, name):
        rows = [r for r in event_rows if r["event"] == name]
        rows.sort(key=lambda r: int(r["minute"]))
        length = 1440 if name == "bridge" else 600
        require([int(r["minute"]) for r in rows] == list(range(-length, length)), name)
        return [sum(int(r["launches"]) for r in rows[i:i + 60])
                for i in range(0, len(rows), 60)]

    age = read("products/token_age.csv")
    hours = read("products/temporal_hours.csv")
    events = read("products/calendar_event.csv")
    days = read("products/entry_days.csv")
    weekly = read("products/participation.csv")
    conc = read("products/concentration.csv")
    meta = read("products/metadata_checkpoints.csv")
    inquiry = read("examples/inquiry.csv")
    examples = read("examples/disciplines.csv")
    require([len(age), len(hours), len(events)] == [630, 504, 12240], "source inventory")
    rows, hhi = {}, []

    def add(f, m, o, values):
        rows.setdefault((f, m, o), []).append(values)

    for i, platform in enumerate(PLATFORMS):
        w, c = select(weekly, platform)[0], select(conc, platform)[0]
        n = int(w["active_any_day"])
        hhi.append(float(c["hhi"]))
        history = select(age, platform)
        periods = {h: [r for r in history if int(r["age_h"]) == h] for h in (24, 48, 72)}
        require(all(len(group) == 70 for group in periods.values()), "age coverage")

        def counts(key):
            return [sum(r[key] == "yes" for r in group) for group in periods.values()]

        daily = sorted(select(days, platform), key=lambda r: r["date"])
        add(2, 1, 0, [int(r["launches"]) for r in daily])
        trades = [sum(int(r["creation_trade"]) for r in periods[24]),
                  counts("active")[0], counts("active_ex_creation")[0]]
        for o in range(3):
            add(3, 0, o, trades)
        for o, key in enumerate(["launch_venue_active", "active"]):
            add(3, 1, o, counts(key))
        for o, key in enumerate(["active", "active_ex_creation", "ever"]):
            for f in (4, 6):
                add(f, 0, o, counts(key))
        grid = sorted(select(hours, platform), key=lambda r: r["hour_utc"])
        for o, key in enumerate(["edges", "launches"]):
            add(4, 1, o, [int(r[key]) for r in grid])
        day = periods[24]
        add(4, 0, "paper", [sum((r["creation_trade"] == "1", r["active_ex_creation"] == "yes") == pair
                                for r in day)
                            for pair in [(True, True), (True, False), (False, True), (False, False)]])
        add(4, 1, "paper", [100 * float(w["all_days_share"]), *rows[4, 1, 0][i]])
        changes = []
        for o, name in enumerate(["bridge", "cpi"]):
            series = hourly(select(events, platform), name)
            mid = len(series) // 2
            before, after = sum(series[:mid]), sum(series[mid:])
            changes.extend([before, after, 100 * (after - before) / before])
            for f, m in [(4, 2), (6, 3)]:
                add(f, m, o, series)
        add(4, 2, "paper", changes)
        add(5, 1, 0, [100 * int(c["once"]) / n, 100 * int(c["top1_volume"]) / int(c["launches"])])
        add(5, 2, 0, [100 * int(w[k]) / n for k in ("active_multiple_days", "active_all_days")])
        add(5, 4, 0, [100 * float(w[k]) for k in ("mean_jaccard", "all_days_share")])
        case = {r["variable"]: float(r["value"]) for r in inquiry if r["scope"] == platform}
        add(6, 1, 0, [100 * case["fee_mentions"] / [70, 29, 22][i]])
        add(6, 2, 0, [case["earlier_share"], case["later_share"]])
    rows[5, 0, 0] = [[int(r["observed"]) for r in meta]]
    rows[5, 3, 0] = [[float(r["value"])] for r in examples if r["discipline"] == "Finance"]
    return rows, hhi


def canvas(page):
    """Check the painted pixels, rather than relying only on control labels."""
    return page.locator("#plot").evaluate("""el => {
        const px = el.getContext('2d').getImageData(0,0,el.width,el.height).data;
        let hash = 0, count = 0;
        for (let i=0; i<px.length; i+=4) {
            if (!px[i+3]) continue;
            count++;
            hash = (Math.imul(hash,31) + px[i]+257*px[i+1]+px[i+2]+i)|0;
        }
        if (count<100 || el.width<180) throw Error("Empty canvas");
        return hash;
    }""")


def check_export(page, click, key, expected, zh, stats):
    fig, mode, option = key
    with page.expect_download(timeout=10000) as grab:
        click("#export")
    download = grab.value
    name = f"web3ai4io-figure{fig}-{mode}-{option}.csv"
    require(download.suggested_filename == name, "download filename")
    content = download.path().read_bytes()
    download.delete()
    rows = list(csv.reader(io.StringIO(content.decode("utf-8-sig")), strict=True))
    labels = page.locator("#legend button").all_text_contents()
    require([r[0] for r in rows[1:]] == labels, f"legend / CSV row names: {name}")
    require(rows[0][0] == ("序列" if zh else "Series"), "CSV language")
    require(all(len(r) == len(rows[0]) and all(x.strip() for x in r) for r in rows), "CSV shape")
    if key not in expected:
        require((fig, mode) in [(1, 0), (2, 0), (6, 4)] and len(rows) == len(rows[0]) == 4,
                "illustration export")
    else:
        require(len(expected[key]) == len(rows) - 1, f"series count: {name}")
        if len(expected[key]) == 3:
            require(labels == CHAINS, "chain order")
        for i, (actual, target) in enumerate(zip(rows[1:], expected[key])):
            require(len(actual) == len(target) + 1, f"series length: {name}")
            for j, (x, y) in enumerate(zip(actual[1:], target)):
                require(math.isclose(float(x), y, rel_tol=1e-10, abs_tol=1e-10),
                        f"{name} ({i},{j}) got {x}, expected {y}")
                stats["numeric_cells"] += 1
    stats["exports"] += 1


def check_figure_four(page, mode, opt, rows, hhi, zh):
    titles = ["市场进入", "市场结构", "市场动态"] if zh else [
        "Market entry", "Market structure", "Market dynamics"]
    require(page.locator("#step").text_content().startswith(titles[mode]), "market dimension")
    cells = page.locator("#data tbody tr").evaluate_all(
        "rs => rs.map(r => Array.from(r.cells, c => c.innerText.replaceAll(',','').trim()))")
    require([r[0] for r in cells] == CHAINS, "Figure 4 chain labels")
    for i, row in enumerate(cells):
        series = rows[4, mode, opt][i]
        if mode == 0:
            target = ([] if opt == 2 else [rows[3, 0, 0][i][0]]) + series
        elif mode == 1:
            target = [sum(rows[4, 1, o][i]) for o in (0, 1)] + [round(hhi[i], 5)]
        else:
            mid = len(series) // 2
            target = [sum(series[:mid]), sum(series[mid:])]
        require(list(map(float, row[1:])) == target, f"Figure 4 table mismatch: {row}")


def check_paper(page, click, rows, zh, stats):
    """Optional paper view is checked only in releases that include this control."""
    button = page.locator("#paperBtn")
    if not button.count():
        return
    click("#paperBtn")
    plate = page.locator("#paper svg")
    for mode in (0, 2, 1):
        click(f"#modes button[data-idx='{mode}']")
        require(plate.is_visible() and button.get_attribute("aria-pressed") == "true", "paper view")
        marks = page.locator("#paper [data-tip]")
        require(marks.count() == [4, 6, 6][mode], "interactive paper elements")
        tip = page.locator("#bubble")
        # Let SVG layout complete before transferring keyboard focus.
        page.evaluate("() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(() => done(true))))")
        marks.first.focus()
        page.wait_for_function("""() => {
          const m=document.querySelector('#paper [data-tip]'), b=document.getElementById('bubble');
          return document.activeElement===m && !!b.getClientRects().length && b.textContent.includes(m.dataset.tip);
        }""",timeout=3000)
        require(tip.is_visible() and marks.first.get_attribute("data-tip") in tip.text_content(),
                "missing paper tooltip")
        if mode == 1:
            for key, hour in [("End", 167), ("Home", 0), ("ArrowRight", 1)]:
                marks.first.press(key)
                require(marks.first.get_attribute("aria-valuenow") == str(hour)
                        and str(rows[4, 1, 0][0][hour]) in tip.text_content().replace(",", ""),
                        "hourly profile navigation")
        marks.first.press("Escape")
        require(tip.is_hidden(), "paper tooltip dismissal")
        before = page.locator("#metric").inner_text()
        click("#legend button:first-child")
        require(page.locator("#metric").inner_text() != before, "paper chain filter")
        click("#legend button:first-child")
        require(page.locator("#metric").inner_text() == before, "paper chain restoration")
        check_export(page, click, (4, mode, "paper"), rows, zh, stats)
        stats["paper_views"] += 1
        require(page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), "paper overflow")
        fragment = urlsplit(page.url).fragment
        flags = dict(parse_qsl(fragment))
        require(flags.get("view") == "paper" and flags["mode"] == str(mode), "paper URL")
    page.goto(URL + "?paper=1#" + fragment)
    require(plate.is_visible() and button.get_attribute("aria-pressed") == "true", "paper deep link")
    click("#paperBtn")
    require(page.locator("#plot").is_visible() and plate.is_hidden(), "return to explorer")
    stats["paper"] += 1


def test(browser, body, rows, hhi, zh, stats):
    lang = "zh" if zh else "en"
    size = {"width": 390, "height": 850} if zh else {"width": 1350, "height": 940}
    ctx = browser.new_context(viewport=size, accept_downloads=True, is_mobile=zh,
                              has_touch=zh, service_workers="block", device_scale_factor=1)
    errors = []

    def handle(route):
        request = route.request.url.split("?")[0].split("#")[0]
        if request == URL:
            route.fulfill(status=200, body=body, content_type="text/html; charset=utf-8")
        elif request == "http://127.0.0.1/favicon.ico":
            route.fulfill(status=204, body="")
        else:
            errors.append("unexpected request")
            route.abort()

    ctx.route("**/*", handle)
    page = ctx.new_page()
    page.set_default_timeout(10000)
    page.on("pageerror", lambda ex: errors.append(str(ex)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    page.goto(URL)
    by = page.locator

    def click(selector):
        if zh:
            by(selector).tap()
        else:
            by(selector).click()

    def state(fig, mode, opt):
        fragment = dict(parse_qsl(urlsplit(page.url).fragment))
        for key, value in dict(fig=fig, mode=mode, option=opt, lang=lang).items():
            require(fragment.get(key) == str(value), f"deep link key: {key}")
        require(by("html").get_attribute("lang") == lang, "language")
        for bar, index in (("menu", fig - 1), ("modes", mode), ("controls", opt)):
            if bar == "controls" and (fig, mode) not in OPTIONS:
                continue
            selected = by(f'#{bar} button[aria-pressed=true]')
            require(selected.count() == 1 and selected.get_attribute("data-idx") == str(index), bar)
        require(page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), "horizontal overflow")
        require(by("#data tbody tr").count() and by("#answer").is_hidden(), "table or hidden answer")
        for selector in ("#question", "#summary", "#answer", "#step", "#exercise"):
            text = by(selector).text_content().strip()
            require(text and bool(re.search("[一-龥]", text)) == zh, f"wrong language: {selector}")
        for selector, suffix in (("#table", ".csv"), ("#figure", ".pdf"), ("#fields", "fields.csv")):
            require(by(selector).get_attribute("href").endswith(suffix), selector)
        hf = by("#dataset").get_attribute("href")
        require(by("#hf").get_attribute("href").startswith(hf + "/viewer/"), "dataset link")
        if fig == 4:
            check_figure_four(page, mode, opt, rows, hhi, zh)
        return by("#metric").inner_text(), by("#data").inner_text(), canvas(page)

    if zh:
        click("#lang")
    require(by("#cover").is_visible() and by("#atlasLinks button").count() == 6, "animated landing")
    require(page.evaluate("document.body.scrollWidth<=innerWidth+1"),"landing width")
    if not zh:
        require(page.evaluate("new Set([...document.querySelectorAll('#atlasLinks button')].map(e=>e.offsetTop)).size===1"),"figure index row")
    page.wait_for_function("() => document.getElementById('hr').value !== '55'", timeout=6000)
    click("#runOcean")
    by("#hr").press("Home")
    time = by("#hourLabel").inner_text()
    for selector, opt in (("#launchLens",1),("#addressLens",0)):
        click(selector)
        for h in (0,1,167):
            if h:
                by("#ocean").press("ArrowRight" if h==1 else "ArrowLeft")
                if h==167:
                    by("#hr").press("End")
            require([int(v.replace(",","")) for v in by("#bands output").all_text_contents()]
                    == [v[h] for v in rows[4,1,opt]], "hourly replay values")
        by("#hr").press("Home")
    require(time == by("#hourLabel").inner_text(),"time reset")
    click("#bands button:first-child")
    require(by("#bands button:first-child").get_attribute("aria-pressed")=="true","isolate chain")
    click("#bands button:first-child")
    click("#trace")
    require(by("#art [data-flow]").count()>=3,"trade route")
    click("#goHome")
    stats["replays"]+=1
    hooks=[[("route",0)],[("preset",0),("date",5)],[("flow",1),("age",0)],[],
           [("sec",0),("day",4),("cell",10),("day",5),("network",2)],
           [("event","cpi"),("term","pool"),None,("est",1),("platform",2)]]
    for f,n in enumerate(MODES,1):
        click(f"#atlasLinks button[data-idx='{f-1}']")
        for m in range(n):
            if m: click(f"#modes button[data-idx='{m}']")
            require(by("#artTab").get_attribute("aria-pressed")=="true","interactive figure")
            require(page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),f"scene overflow {f}-{m}")
            if f==4:
                require(by("#paper svg").is_visible(),"Figure 4 chart")
                click("#legend button:first-child")
                require(by("#legend button:first-child").get_attribute("aria-pressed")=="false","filter")
            elif f==6 and m==2:
                by("#sixLag").press("End")
                require("ACF(24)" in by("#art").inner_text(),"ACF lag")
            else:
                name,val=hooks[f-1][m]
                key=f"#art [data-{name}='{val}']"
                if name in ("term","est"):
                    by(key).press("Enter")
                else: click(key)
                require(by(key).get_attribute("aria-pressed")=="true", f"{f} {m} {key}")
                if name=="term":
                    by("#art [data-link='2-0']").press("Enter")
                    require(by("#art [data-link='2-0']").get_attribute("aria-pressed")=="true","Sankey")
            require(not errors,errors)
            stats["interactive_figures"]+=1
        click("#dataTab")
        require(by("#plot").is_visible() and by("#data").is_visible(),"data switch")
        click("#goHome")
    page.goto(URL+"?legacy#fig=4&mode=1&option=0&lang="+lang)
    state(4, 1, 0)
    check_paper(page, click, rows, zh, stats)
    click("#layerTitle")
    require(by("#layers .layer").count() == 5 and by("#layers").is_visible(), "layers")
    click("#layerTitle")
    for fig, n in enumerate(MODES, 1):
        click(f"#menu button[data-idx='{fig - 1}']")
        require(by("#modes button").count() == n, f"Figure {fig} mode count")
        for mode in range(n):
            print(f"{lang} | Figure {fig} | view {mode + 1} of {n}", flush=True)
            click(f"#modes button[data-idx='{mode}']")
            count = OPTIONS.get((fig, mode), 0)
            require(by("#controls button").count() == count, "control count")
            original = state(fig, mode, 0)
            click("#flat")
            require(by("#flat").inner_text() == "3D" and canvas(page) != original[-1], "2D view")
            click("#flat")
            require(canvas(page) == original[-1], "3D restored")
            stats["2D_3D"] += 1
            click("#quizBtn")
            require(by("#answer").is_visible(), "quiz reveal")
            click("#quizBtn")
            require(by("#answer").is_hidden(), "quiz hide")
            stats["quizzes"] += 1
            if by("#legend button").count() > 1:
                click("#legend button:first-child")
                require(by("#legend button:first-child").get_attribute("aria-pressed") == "false"
                        and canvas(page) != original[-1], "legend toggle")
                click("#reset")
                require(canvas(page) == original[-1], "legend reset")
                stats["legend_resets"] += 1
            if (fig, mode) == (4, 1):
                click("#zoomIn")
                require(canvas(page) != original[-1], "zoom in")
                click("#zoomOut")
                require(canvas(page) == original[-1], "zoom out")
                by("#plot").press("ArrowRight")
                require(canvas(page) != original[-1], "keyboard rotation")
                click("#reset")
                by("#plot").scroll_into_view_if_needed()
                rect = by("#plot").bounding_box()
                x = rect["x"] + rect["width"] / 2
                y = rect["y"] + rect["height"] / 2
                page.mouse.move(x, y)
                page.mouse.down()
                page.mouse.move(x + 50, y + 22)
                page.mouse.up()
                require(canvas(page) != original[-1], "pointer drag")
                click("#reset")
                require(canvas(page) == original[-1], "pose reset")
                stats["zoom_rotate_reset"] += 1
            for opt in range(max(1, count)):
                if count:
                    click(f"#controls button[data-idx='{opt}']")
                    stats["controls"] += 1
                current = state(fig, mode, opt)
                if opt:
                    require(current != original, "inert control")
                check_export(page, click, (fig, mode, opt), rows, zh, stats)
                fragment = urlsplit(page.url).fragment
                page.goto(URL + f"?reload={stats['exports']}#" + fragment)
                require(state(fig, mode, opt) == current, "deep-link restoration")
                stats["deep_links"] += 1
            stats["views"] += 1
            require(not errors, errors)
        stats["figures"] += 1
    click("#next")
    state(1, 0, 0)
    if page.locator('#f6More').count():
        click("#menu button[data-idx='5']")
        for m in range(1,5):
            click(f"#modes button[data-idx='{m}']")
            if not page.locator("#f6Viz").is_visible():
                click("#f6More summary")
            require(page.locator("#f6Viz").is_visible(),"Figure 6 supplemental control")
            require(page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),"Figure 6 overflow")
            if m==1:
                require(page.locator("#f6Viz .cloud b").first.inner_text()=="44","Fee count")
            if m==2:
                require("0.1092" in page.locator("#f6Viz").inner_text(),"Forecast MAE")
            if m==3:
                require([x.replace("−","-") for x in page.locator("#f6Viz .signed b").all_text_contents()]==["+15.94","-12.99","+8.02","+9.34"],"Event diagnostics")
            if m==4:
                cap=page.locator("#f6Cap")
                require("0.15408" in page.locator("#capText").inner_text(),"90 percent coverage")
                for key, val in [("Home","0.00364"),("End","0.19756")]:
                    cap.press(key)
                    require(val in page.locator("#capText").inner_text(),"Policy frontier endpoint")
                stats["pareto"]+=1
                for selector in ["#f6Order","#f6Trial"]:
                    slider=page.locator(selector)
                    slider.press("Home")
                    require(page.locator("#f6Share0").inner_text()=="10.00%" if selector=="#f6Order" else "0/101" in page.locator("#f6Search").inner_text(),"Low endpoint")
                    slider.press("End")
                    require(page.locator("#f6Share0").inner_text()=="1.00%" if selector=="#f6Order" else "85/101" in page.locator("#f6Search").inner_text(),"High endpoint")
            stats["inquiry_extensions"]+=1
    require(not errors, errors)
    ctx.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("html", nargs="?", type=Path, default=HUB / "space/index.html")
    parser.add_argument("--dataset", type=Path, default=HUB / "dataset")
    parser.add_argument("--profile", choices=["both", "en", "zh"], default="both")
    args = parser.parse_args()
    html = args.html.read_bytes()
    print("HTML SHA256", hashlib.sha256(html).hexdigest(), flush=True)
    rows, hhi = reference_data(args.dataset)
    stats = Counter()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROME_BIN") or None, headless=True,
            args=["--disable-dev-shm-usage", "--disable-background-networking", "--host-resolver-rules=MAP * ~NOTFOUND"])
        try:
            for zh in (False, True):
                if args.profile in ("both", "zh" if zh else "en"):
                    test(browser, html, rows, hhi, zh, stats)
        finally:
            browser.close()
    print("PASS", json.dumps(stats, sort_keys=True))


if __name__ == "__main__":
    main()
