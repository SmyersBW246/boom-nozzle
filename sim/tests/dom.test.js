// DOM test: the failure overlay appears at the computed failure pressure and not 0.5 psig below it.
// Needs Playwright (npm i -D playwright). Skips when it is not installed.
// Verified by hand in a browser on 2026-12-20: S, 0.125 in acrylic cover, p_fail 93.15 psig,
// overlay off at 92.5, on at 94.0 with "FAILURE: Cover plate cracks at 93.2 psig".
const test = require("node:test"), assert = require("node:assert"), path = require("path"), http = require("http"), fs = require("fs");
let pw = null; try { pw = require("playwright"); } catch (e) { }

test("failure overlay triggers at p_fail", { skip: !pw && "playwright not installed" }, async () => {
  const root = path.join(__dirname, "../app");
  const srv = http.createServer((q, r) => fs.readFile(path.join(root, q.url === "/" ? "index.html" : q.url), (e, d) => { r.writeHead(e ? 404 : 200); r.end(d); }));
  await new Promise(r => srv.listen(0, "127.0.0.1", r));
  const b = await pw.chromium.launch(), p = await b.newPage();
  try {
    await p.goto(`http://127.0.0.1:${srv.address().port}/`);
    const res = await p.evaluate(() => {
      const set = (id, v) => { const e = document.getElementById(id); e.value = v; e.dispatchEvent(new Event("input")); };
      const on = () => document.getElementById("fail").classList.contains("on");
      set("t", 0.125);
      const pf = window.lastResult.struct.modes.find(m => m.key === "cover").p_fail;
      set("p0", Math.floor((pf - 0.5) * 2) / 2); const below = on();
      set("p0", Math.ceil((pf + 0.5) * 2) / 2); const above = on();
      return { pf, below, above, txt: document.getElementById("failtxt").textContent };
    });
    assert.ok(res.pf > 0 && res.pf < 150);
    assert.strictEqual(res.below, false); assert.strictEqual(res.above, true);
    assert.match(res.txt, /FAILURE: Cover plate cracks at \d+\.\d psig/);
  } finally { await b.close(); srv.close(); }
});
