"""Local-only Chromium visual QA and screenshots; optional websocket-client dependency."""

import argparse
import base64
import json
from pathlib import Path
import socket
import subprocess
import tempfile
import time
from urllib.request import build_opener, ProxyHandler
from zipfile import ZipFile

import websocket

ROOT = Path(__file__).resolve().parents[1]
HTTP = build_opener(ProxyHandler({}))


def wait_for(callback, seconds=35):
    end = time.monotonic() + seconds
    last = None
    while time.monotonic() < end:
        try:
            result = callback()
            if result:
                return result
        except Exception as exc:
            last = exc
        time.sleep(0.25)
    raise RuntimeError(f"Timed out: {last}")


class CDP:
    def __init__(self, url):
        self.socket = websocket.create_connection(url, timeout=20, suppress_origin=True)
        self.id = 0

    def send(self, method, **params):
        self.id += 1
        msg_id = self.id
        self.socket.send(json.dumps({"id": msg_id, "method": method, "params": params}))
        while True:
            result = json.loads(self.socket.recv())
            if result.get("id") == msg_id:
                if "error" in result:
                    raise RuntimeError(result["error"])
                return result.get("result", {})

    def js(self, expression):
        result = self.send("Runtime.evaluate", expression=expression, returnByValue=True)
        if "exceptionDetails" in result:
            raise RuntimeError(result["exceptionDetails"])
        return result["result"].get("value")

    def click(self, expression):
        def position():
            return self.js(f"""(() => {{let e=({expression}); if(!e)return null;
               e.scrollIntoView({{block:'center',inline:'center'}}); let r=e.getBoundingClientRect();
               return r.width && r.height ? {{x:r.x+r.width/2,y:r.y+r.height/2}} : null;}})()""")
        point = wait_for(position)
        time.sleep(0.18)
        for event in ("mousePressed", "mouseReleased"):
            self.send("Input.dispatchMouseEvent", type=event, x=point["x"], y=point["y"],
                      button="left", clickCount=1)
        time.sleep(0.5)

    def click_text(self, selector, label):
        self.click(find_text(selector, label))

    def scroll_to(self, label):
        expression = find_text("h1,h2,h3,h4", label)
        wait_for(lambda: self.js(f"""(() => {{let e=({expression});
            if(!e)return false; e.scrollIntoView({{block:'start'}});return true;}})()"""))
        time.sleep(0.3)

    def screenshot(self, path):
        time.sleep(0.5)
        data = self.send("Page.captureScreenshot", format="png", captureBeyondViewport=False)["data"]
        path.write_bytes(base64.b64decode(data))
        print(f"Captured {path.name}", flush=True)


def find_text(selector, label):
    return ("Array.from(document.querySelectorAll(" + json.dumps(selector) + ")).find(e=>"
            "e.getBoundingClientRect().width>0 && e.getBoundingClientRect().height>0 && "
            "e.innerText.trim()===" + json.dumps(label) + ")")


def http_json(url):
    with HTTP.open(url, timeout=3) as r:
        return json.load(r)


def choose_portfolio(cdp, name):
    cdp.click("""Array.from(document.querySelectorAll('[data-testid="stSelectbox"]'))
        .find(e=>e.innerText.includes('Portfolio selection'))?.querySelector('[role="combobox"]')""")
    cdp.click_text('[role="option"]', name)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--chrome", default=r"C:\Program Files\Google\Chrome\Application\chrome.exe")
    parser.add_argument("--python", default=str(ROOT / "venv" / "Scripts" / "python.exe"))
    parser.add_argument("--output", type=Path, default=ROOT / "assets" / "screenshots" / "p01")
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    # Use loopback only, with no telemetry and disposable browser/session storage.
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    server = browser = cdp = None
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    with tempfile.TemporaryDirectory(prefix="p01-browser-qa-") as temp:
        temp = Path(temp)
        downloads = temp / "downloads"
        downloads.mkdir()
        try:
            server = subprocess.Popen([args.python, "-m", "streamlit", "run", "app.py",
                                       "--server.address", "127.0.0.1", "--server.port", str(port),
                                       "--server.headless", "true", "--browser.gatherUsageStats", "false",
                                       "--client.toolbarMode", "minimal"],
                                      cwd=ROOT, creationflags=flags, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            url = f"http://127.0.0.1:{port}"
            wait_for(lambda: HTTP.open(url + "/_stcore/health", timeout=2).read() == b"ok")
            profile = temp / "browser"
            browser = subprocess.Popen([args.chrome, "--headless=new", "--disable-gpu", "--no-first-run",
                                        "--no-default-browser-check", "--disable-background-networking",
                                        "--disable-extensions", "--window-size=1600,1050",
                                        "--remote-debugging-port=0", f"--user-data-dir={profile}", "about:blank"],
                                       creationflags=flags, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            active = profile / "DevToolsActivePort"
            debug_port = wait_for(lambda: active.read_text().splitlines()[0])
            page = wait_for(lambda: next(p for p in http_json(f"http://127.0.0.1:{debug_port}/json/list")
                                        if p["type"] == "page"))
            cdp = CDP(page["webSocketDebuggerUrl"])
            cdp.send("Page.enable")
            cdp.send("Emulation.setDeviceMetricsOverride", width=1600, height=1050, deviceScaleFactor=1, mobile=False)
            cdp.send("Page.navigate", url=url)
            wait_for(lambda: cdp.js("document.body.innerText.includes('Maturity assessment') && document.body.innerText.includes('Assessment Summary Table')"))
            cdp.screenshot(output / "01_assessment.png")
            cdp.scroll_to("2. Assessment Results")
            wait_for(lambda: cdp.js("document.body.innerText.includes('50.0/100') && document.querySelectorAll('.js-plotly-plot .main-svg').length >= 2"))
            cdp.screenshot(output / "02_assessment_results.png")

            cdp.click_text('[role="tab"]', "Transformation simulator")
            wait_for(lambda: cdp.js("document.body.innerText.includes('Transformation scenario')"))
            choose_portfolio(cdp, "Balanced")
            wait_for(lambda: cdp.js("document.body.innerText.includes('56.67/100')"))
            cdp.scroll_to("Transformation scenario")
            cdp.screenshot(output / "03_simulation_settings.png")
            cdp.scroll_to("3. Scenario results")
            cdp.screenshot(output / "04_simulation_results.png")
            # Exercise actual browser constraints, not only AppTest.
            budget_widget = """Array.from(document.querySelectorAll('[data-testid="stNumberInput"]'))
                .find(e=>e.innerText.includes('Transformation budget'))"""
            cdp.click(f"({budget_widget}).querySelectorAll('button')[0]")
            wait_for(lambda: cdp.js("document.body.innerText.includes('Portfolio infeasible. No post-intervention scores are calculated.') && document.body.innerText.includes('Budget shortfall (units)')"))
            cdp.scroll_to("3. Scenario results")
            cdp.screenshot(output / "10_infeasible_portfolio.png")
            cdp.click(f"({budget_widget}).querySelectorAll('button')[1]")
            wait_for(lambda: cdp.js("document.body.innerText.includes('56.67/100')"))

            cdp.click_text('[role="tab"]', "Strategy comparison")
            wait_for(lambda: cdp.js("document.body.innerText.includes('Highest simulated RCI among displayed feasible alternatives: Balanced')"))
            cdp.scroll_to("1. Compare alternative portfolios")
            cdp.screenshot(output / "05_strategy_comparison.png")
            cdp.scroll_to("2. Deterministic sensitivity analysis")
            cdp.screenshot(output / "11_effectiveness_sensitivity.png")
            cdp.click_text("label", "Budget feasibility")
            wait_for(lambda: cdp.js("document.body.innerText.includes('The current simulator budget is always included.')"))
            cdp.scroll_to("2. Deterministic sensitivity analysis")
            cdp.screenshot(output / "12_budget_sensitivity.png")
            cdp.click_text("label", "Strategic weighting")
            wait_for(lambda: cdp.js("document.body.innerText.includes('highest-ranked displayed portfolio changes')"))
            cdp.scroll_to("2. Deterministic sensitivity analysis")
            cdp.screenshot(output / "06_weighting_sensitivity.png")

            cdp.click_text('[role="tab"]', "Research exports")
            wait_for(lambda: cdp.js("document.body.innerText.includes('All included runs have been replayed')"))
            cdp.scroll_to("Research exports and reproducibility")
            cdp.screenshot(output / "07_research_exports.png")
            cdp.scroll_to("2. Download research files")
            cdp.screenshot(output / "08_research_downloads.png")
            cdp.send("Browser.setDownloadBehavior", behavior="allow", downloadPath=str(downloads))
            cdp.click_text("button", "Download replayable scenario (JSON)")
            scenario = wait_for(lambda: next(iter(downloads.glob("*.json")), None))
            wait_for(lambda: scenario.stat().st_size > 100)
            subprocess.run([args.python, "-m", "src.research_export", str(scenario)], cwd=ROOT, check=True)
            cdp.click_text("button", "Download research package (ZIP)")
            archive_path = wait_for(lambda: next(iter(downloads.glob("*.zip")), None))
            wait_for(lambda: archive_path.stat().st_size > 100)
            cdp.click_text("button", "Download run summary (CSV)")
            runs_path = wait_for(lambda: next(iter(downloads.glob("*.csv")), None))
            wait_for(lambda: runs_path.stat().st_size > 100)
            with ZipFile(archive_path) as archive:
                assert archive.read("scenario.json") == scenario.read_bytes()
                assert archive.read("runs.csv") == runs_path.read_bytes()
                assert set(archive.namelist()) == {"scenario.json", "runs.csv", "domain_scores.csv",
                                                 "intervention_assumptions.csv", "opportunity_differences.csv"}
            cdp.click_text('[role="tab"]', "Model, methodology & data sources")
            wait_for(lambda: cdp.js("document.body.innerText.includes('The literature informs what we model and why.')"))
            cdp.scroll_to("Model, methodology and data sources")
            cdp.screenshot(output / "13_methodology_sources.png")
            cdp.scroll_to("3. Strategic weights and their origin")
            cdp.screenshot(output / "14_methodology_weights.png")
            cdp.scroll_to("4. Datasets and intervention assumptions")
            cdp.screenshot(output / "15_methodology_datasets.png")
            cdp.scroll_to("5. How the calculations work")
            cdp.screenshot(output / "16_methodology_calculations.png")
            cdp.click_text('[role="tab"]', "Research exports")
            # A narrow-screen smoke inspection (data grids may scroll inside their own containers).
            cdp.send("Emulation.setDeviceMetricsOverride", width=390, height=844, deviceScaleFactor=1, mobile=False)
            cdp.scroll_to("Research exports and reproducibility")
            cdp.screenshot(output / "09_narrow_research.png")
            print("Browser workflow completed on loopback; downloaded JSON replayed and ZIP/CSV verified.", flush=True)
        finally:
            if cdp:
                cdp.socket.close()
            for process in (browser, server):
                if process and process.poll() is None:
                    process.terminate()
                    try:
                        process.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        process.kill()
                        process.wait()


if __name__ == "__main__":
    main()
