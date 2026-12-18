import { test, expect } from '@playwright/test';
import { pathToFileURL } from 'url';
import path from 'path';

// demo файлыг file:// URL болгоно (зам дахь зай, кирилл үсгийг зөв кодлоно)
const pageUrl = (name: string) => pathToFileURL(path.resolve(__dirname, '..', name)).href;

// Аль хуудсыг шалгахаа орчны хувьсагчаар сольно:
//   DEMO=demo-v2.html npx playwright test
const DEMO = process.env.DEMO ?? 'demo-v1.html';

test(`id локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.locator('#loginBtn').click();
});

// Ажил 3: AI-ийн санал болгосон (self-healing) локатор — prompts/ajil3.md, нэр дэвшигч #1 (итгэлцэл 0.95)
//   DEMO=demo-v2.html npx playwright test -g self-healing
test(`self-healing (AI) локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.locator('button[type="submit"]:has-text("Нэвтрэх")').click();
});

// Ажил 3: семантик локатор (урьдчилан сэргийлэлт) — v1, v2 хоёуланд ажиллах ёстой
//   npx playwright test -g семантик
//   DEMO=demo-v2.html npx playwright test -g семантик
test(`семантик локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.getByRole('button', { name: 'Нэвтрэх' }).click();
});
