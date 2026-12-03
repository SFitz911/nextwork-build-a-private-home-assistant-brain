// Log in through the normal HA login page (owner credentials from ~/.nw-ha/.owner) and capture the dashboard
// with Workshop Light, then the Assist dialog after a typed command.
import { chromium } from "playwright-core";
import fs from "node:fs";
const S = process.env.NW_HA_STATE || `${process.env.HOME}/.nw-ha`;
const url = `http://127.0.0.1:${fs.readFileSync(`${S}/.port`, "utf8").trim()}`;
const cred = Object.fromEntries(fs.readFileSync(`${S}/.owner`, "utf8").trim().split("\n").map((l) => l.split("=")));
const b = await chromium.launch({ executablePath: "/usr/bin/google-chrome" });
const p = await b.newPage({ viewport: { width: 1280, height: 800 } });
await p.goto(url + "/");
await p.waitForSelector("input[name=username], ha-auth-flow", { timeout: 60000 });
await p.locator("input[name=username]").first().fill(cred.username);
await p.locator("input[name=password]").first().fill(cred.password);
await p.keyboard.press("Enter");
await p.waitForURL(/lovelace|workshop/, { timeout: 60000 });
await p.goto(url + "/lovelace/workshop"); await p.waitForTimeout(6000);
await p.screenshot({ path: "docs/dashboard-workshop-light.png" });
await b.close();
console.log("saved docs/dashboard-workshop-light.png");
