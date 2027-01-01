import { chromium } from 'playwright';
const U = 'http://127.0.0.1:8810/';
const b = await chromium.launch();
for (const [nome, vp] of [['pc', { width: 1280, height: 900 }], ['cel', { width: 390, height: 844 }]]) {
  const p = await b.newPage({ viewport: vp, deviceScaleFactor: 1 });
  await p.goto(U + '#/licao/quatro-rotas-pela-grade');
  await p.waitForTimeout(1500);
  for (let n = 0; n < 12; n++) {
    const bt = p.locator('.foco-btn'); const t = (await bt.textContent().catch(()=>''))||'';
    if (await p.locator('.bancada-grade').count()) break;
    if (await p.locator('.pv-op input').count()) { await p.locator('.pv-op input').first().check(); await p.locator('.pv-conf input').nth(1).check(); }
    await bt.click(); await p.waitForTimeout(400);
  }
  await p.screenshot({ path: `${nome}-0.png`, fullPage: true });
  const gs = p.locator('.gr-gaveta');
  // abre 5 na ordem linha a linha
  for (const [i,j] of [[0,0],[0,1],[0,2],[0,3],[1,0]]) await p.locator(`.gr-gaveta[data-i="${i}"][data-j="${j}"]`).click();
  await p.locator('.gr-gaveta[data-i="2"][data-j="2"]').click(); await p.locator('.gr-gaveta[data-i="2"][data-j="2"]').click();
  await p.screenshot({ path: `${nome}-1.png`, fullPage: true });
  for (const [i,j] of [[1,1],[1,2],[1,3],[2,0],[2,1],[2,2],[2,3]]) await p.locator(`.gr-gaveta[data-i="${i}"][data-j="${j}"]`).click();
  await p.waitForTimeout(500);
  await p.screenshot({ path: `${nome}-2.png`, fullPage: true });
}
await b.close();
