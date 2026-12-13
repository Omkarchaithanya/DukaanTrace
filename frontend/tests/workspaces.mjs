// Run with a local Playwright installation and Chromium browser.
import assert from 'node:assert/strict';
import { mkdtemp, mkdir } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';
import { spawn, spawnSync } from 'node:child_process';
import { createServer } from 'node:net';
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.BAHI_PLAYWRIGHT || 'playwright');
const root = fileURLToPath(new URL('../../', import.meta.url));
const directory = await mkdtemp(join(tmpdir(), 'bahi-browser-'));
const images = join(root, 'docs', 'screenshots');
await mkdir(images, { recursive: true });
const free = createServer();
await new Promise((r) => free.listen(0, '127.0.0.1', r));
const port = free.address().port;
await new Promise((r) => free.close(r));
const apiOrigin = 'http://127.0.0.1:' + port;
const python =
  process.env.BAHI_PYTHON ||
  resolve(
    root,
    process.platform === 'win32'
      ? '.venv/Scripts/python.exe'
      : '.venv/bin/python',
  );
const api = spawn(
  python,
  [
    '-m',
    'uvicorn',
    'backend.app.main:app',
    '--host',
    '127.0.0.1',
    '--port',
    String(port),
  ],
  {
    cwd: root,
    windowsHide: true,
    env: { ...process.env, XAI_API_KEY: '', BAHI_DB_PATH: join(directory, 'review.db') },
    stdio: ['ignore', 'pipe', 'pipe'],
  },
);
let logs = '';
api.stdout.on('data', (v) => (logs += v));
api.stderr.on('data', (v) => (logs += v));
let browser;
try {
  let ready = false;
  for (let i = 0; i < 300 && !ready && api.exitCode === null; i++) {
    ready = await fetch(apiOrigin + '/api/v1/health')
      .then((r) => r.ok)
      .catch(() => false);
    if (!ready) await new Promise((r) => setTimeout(r, 200));
  }
  assert.ok(
    ready,
    logs || 'Temporary backend did not start within 60 seconds.',
  );
  const proof = await fetch(apiOrigin + '/api/v1/policy/evaluate', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      peril: 'monsoon_flood',
      location_type: 'insured_premises',
      loss_paise: 30000000,
    }),
  });
  assert.equal(proof.status, 200, logs);
  assert.equal((await proof.json()).hypothetical_payout_paise, 25000000);
  const url = apiOrigin + '/';
  browser = await chromium.launch({
    headless: true,
    args: ['--disable-gpu'],
    executablePath: process.env.BAHI_CHROMIUM || undefined,
  });
  const page = await browser.newPage({
    viewport: { width: 1440, height: 980 },
    reducedMotion: 'reduce',
  });
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  page.setDefaultTimeout(30000);
  const snap = async (name) => {
    await page.screenshot({
      path: join(images, name + '.png'),
      fullPage: true,
      animations: 'disabled',
    });
  };
  const tab = async (name) => {
    const nav = page.locator('nav:visible');
    await nav
      .getByRole('button', { name: new RegExp('^' + name + '( |$)') })
      .click();
  };
  await page.goto(url);
  await page.locator('.shop-hero').waitFor();
  await snap('bahi');
  const sceneUrl = await page.locator('.monsoon-scene').evaluate(el =>
    getComputedStyle(el,'::before').backgroundImage.match(/url\("([^"]+\.webp)"\)/)?.[1]);
  assert.ok(sceneUrl, 'The shop scene should be included in the production build');
  const scene = await page.request.get(sceneUrl);
  assert.match(scene.headers()['content-type'], /image\/webp/);
  await page.getByRole('button', { name: 'Start judge walkthrough' }).click();
  const guide = page.getByRole('region', { name: 'Judge walkthrough' });
  for (let act = 1; act <= 5; act++) {
    await guide.getByText(`Judge walkthrough · Act ${act} of 5`).waitFor();
    if (act < 5) await guide.getByRole('button', { name: 'Next act' }).click();
  }
  await guide.getByRole('button', { name: 'Exit walkthrough' }).click();
  await tab('Ledger');
  await page.setViewportSize({width:390,height:844});
  await snap('mobile-ledger');
  await page.setViewportSize({width:1440,height:980});
  await page.getByRole('button',{name:'Review a bill',exact:true}).click();
  await page.getByRole('button', { name: /Diwali ₹4L/ }).click();
  await page.getByRole('button', { name: /Confirm & Write/ }).waitFor();
  await page.getByRole('button', { name: /Simulate ₹4L payment callback/ }).click();
  await page.getByText(/Recorded Sandbox Settlement/).waitFor();
  await page.getByRole('button', { name: /Replay Same Idempotency/ }).click();
  await page.getByText(/Duplicate Replayed/).waitFor();
  await page.getByRole('button', { name: 'Dismiss' }).click();
  await snap('intake');
  await page.getByRole('button', { name: /Confirm & Write/ }).click();
  await page.getByText(/Confirmed & sealed/).waitFor();
  await tab('Counterfoil');
  await page.getByRole('button', { name: 'Preview original evidence' }).click();
  await page.locator('dialog[open] .original-preview img').waitFor();
  await page.keyboard.press('Escape');
  await page.getByRole('button', { name: /Verify chain/i }).click();
  await page.locator('.sealed').waitFor();
  await page.getByRole('button', { name: 'Dismiss' }).click();
  await snap('counterfoil');
  await page.getByRole('button', { name: 'Full-screen' }).click();
  await page
    .locator('dialog[open]')
    .screenshot({ path: join(images, 'passport.png') });
  await page.keyboard.press('Escape');
  const portal = page.locator('a.qr-block').first();
  const publicUrl = await portal.getAttribute('href');
  const visitor = await browser.newContext({
    viewport: { width: 390, height: 844 },
  });
  const phone = await visitor.newPage();
  await phone.goto(publicUrl);
  await phone.getByRole('heading', { name: 'VERIFIED', exact: true }).waitFor();
  assert.equal(
    await phone.getByText('Deccan Dry Fruits', { exact: false }).count(),
    0,
  );
  await visitor.close();
  await portal.click();
  await page.getByRole('heading', { name: 'VERIFIED', exact: true }).waitFor();
  await snap('verification');
  await page.goto(url + '#counterfoil');
  await page.getByRole('button', { name: 'Add to dossier' }).click();
  await page.locator('.chain-record').first().click();
  await page.getByRole('button', { name: 'Add to dossier' }).click();
  await page.locator('.dossier input').check();
  const file = page.waitForEvent('download');
  await page
    .getByRole('button', { name: 'Download JSON', exact: true })
    .click();
  assert.equal((await file).suggestedFilename(), 'bahi-dossier.json');
  await page.getByRole('button', { name: /Simulate 1-digit tamper/ }).click();
  await page.locator('.failure').waitFor();
  assert.equal(await page.locator('.sealed').count(), 0);
  await snap('tamper');
  const testPortal = await page
    .locator('a.qr-block')
    .first()
    .getAttribute('href');
  const scan = await browser.newPage();
  await scan.goto(testPortal);
  await scan.getByRole('heading', { name: 'INTEGRITY FAILED' }).waitFor();
  await scan.close();
  await page.getByRole('button', { name: 'Return to merchant ledger' }).click();
  await page.locator('.sealed').waitFor();
  await page.getByRole('button', { name: 'Judge Controls' }).click();
  await page.locator('.judge-drawer[open]').waitFor();
  await page.keyboard.press('Escape');
  await tab('Policy Z3');
  await page.getByText(/Hypothetical amount: ₹/).waitFor();
  assert.equal(await page.getByText(/Z3 VERDICT: PARTIAL/).isVisible(), false);
  await page.getByText('Show proof', {exact:true}).click();
  await page.getByText(/Z3 VERDICT: PARTIAL/).waitFor();
  await page.getByText('Show proof', {exact:true}).click();
  await snap('policy');
  await page.getByText('Location and policy questions', {exact:true}).click();
  await page.getByRole('button', { name: /Test Out-of-Scope/ }).click();
  await page.getByText(/Hypothetical amount: ABSTAIN/).waitFor();
  await tab('Replay');
  await page.getByRole('button', { name: 'Next Step' }).waitFor();
  await snap('replay');
  await page.getByRole('button', { name: /5 Outcome/ }).click();
  await page.locator('.dossier').waitFor();
  for (const name of ['Electrical Short-Circuit', 'Monsoon Waterlogging']) {
    await page.getByRole('button', {name, exact:true}).click();
    for (const stage of ['1 Incident','2 Clause','3 Proof','4 Math','5 Outcome']) {
      await page.getByRole('button',{name:stage}).click();
    }
    await page.getByText('Hypothetical Eligible', {exact:true}).waitFor();
  }
  await page.locator('.dossier input').check();
  const pdfDownload = page.waitForEvent('download');
  await page.getByRole('button', {name:'Download PDF',exact:true}).click();
  assert.equal((await pdfDownload).suggestedFilename(), 'bahi-dossier.pdf');
  await page.getByRole('button',{name:'Send evidence pack to broker desk (sandbox)'}).click();
  await page.getByText(/Latest queued dossier/).waitFor();
  for (const width of [1920, 1440, 1280, 1024, 768, 390]) {
    await page.setViewportSize({ width, height: 900 });
    for (const name of [
      'Ledger',
      'Intake',
      'Counterfoil',
      'Policy Z3',
      'Replay',
    ]) {
      await tab(name);
      await page.waitForTimeout(220);
      const overflow = await page.evaluate(
        () => document.documentElement.scrollWidth - innerWidth,
      );
      assert.ok(
        overflow <= 1,
        `${name} at ${width}px overflows by ${overflow}px`,
      );
      if (width === 390 && name === 'Counterfoil')
        await snap('mobile-counterfoil');
    }
  }
  await tab('Ledger');
  await page.getByRole('button',{name:/DPDP consent granted/}).click();
  await page.getByRole('button',{name:/DPDP consent revoked/}).click();
  await page.getByRole('button',{name:/DPDP consent granted/}).waitFor();
  await page.getByRole('button',{name:'Play',exact:true}).click();
  await tab('Intake');
  const uploadResult = () => page.waitForResponse(r=>r.url().endsWith('/api/v1/evidence/upload'));
  let received = uploadResult();
  await page.getByRole('button',{name:/Smudged Bill/}).click();
  assert.equal((await (await received).json()).review_state,'abstained');
  received = uploadResult();
  await page.getByRole('button',{name:/Poisoned Injection/}).click();
  assert.equal((await received).status(),422);
  for(const language of ['hi-IN','kn-IN']){
    await page.getByLabel('Voice draft language').selectOption(language);
    const voice = page.waitForResponse(r=>r.url().endsWith('/api/v1/evidence/voice'));
    await page.getByRole('button',{name:'Parse Voice Note'}).click();
    const drafts = (await (await voice).json()).drafts;
    assert.deepEqual(drafts.map(d=>d.candidate.amount_paise),[18000000,4200000]);
  }
  await page.getByRole('button',{name:'Judge Controls'}).click();
  await page.getByRole('button',{name:'Open clean demo'}).click();
  await tab('Ledger');
  await page.getByText('₹6,00,000',{exact:true}).first().waitFor();
  // Render a new image on each run. Nothing in the application knows its bytes or amount.
  await page.setViewportSize({width:1440,height:980});
  const bill = await browser.newPage({viewport:{width:1100,height:450}, deviceScaleFactor:1});
  const cents = 10000 + Math.floor(Math.random() * 800000);
  const total = (cents / 100).toFixed(2);
  await bill.setContent('<main style="padding:38px;font:27px/1.6 Arial;color:black;background:white">'+
    '<b>SUPPLIER INVOICE</b><br>Supplier: Orchard Paper House<br>Item: Packing cartons<br>'+
    'Invoice date: unreadable<br>Grand total: INR '+total+'</main>');
  const buffer = await bill.screenshot();
  await bill.close();
  await tab('Intake');
  const currentLedger = async () => (await page.request.get(apiOrigin+'/api/v1/ledger')).json();
  const before = await currentLedger();
  const reading = page.waitForResponse(r=>r.url().endsWith('/api/v1/evidence/upload'), {timeout:90000});
  await page.getByLabel('Upload supplier evidence').setInputFiles({name:'retail-purchase.png',mimeType:'image/png',buffer});
  const draft = await (await reading).json();
  assert.equal(draft.candidate.amount_paise,cents, JSON.stringify(draft));
  assert.equal(draft.candidate.supplier_name,'Orchard Paper House');
  assert.equal(draft.candidate.item_summary,'Packing cartons');
  assert.equal(draft.candidate.invoice_date,null);
  assert.equal(draft.review_state,'abstained');
  assert.equal((await currentLedger()).total_confirmed_stock_paise,before.total_confirmed_stock_paise);
  await page.reload();
  await page.getByText(/What DukaanTrace read/).waitFor();
  assert.ok((await page.locator('details pre').first().innerText()).includes(total));
  await page.getByLabel('Invoice date').fill('2026-12-11');
  await page.getByLabel('Item description').fill('Packing cartons, 2 bundles');
  await snap('unfamiliar-bill-review');
  await page.getByRole('button',{name:/Confirm & Write/}).click();
  await page.getByText(/Confirmed & sealed/).waitFor();
  const after = await currentLedger();
  assert.equal(after.total_confirmed_stock_paise,before.total_confirmed_stock_paise+cents);
  assert.equal(after.entries.length,before.entries.length+1);
  const entry = after.entries.find(e=>e.evidence_id===draft.evidence_id);
  assert.equal(entry.invoice_date,'2026-12-11');
  assert.equal(entry.item_summary,'Packing cartons, 2 bundles');
  assert.equal(entry.evidence_digest,draft.content_digest);
  assert.ok(after.chain.valid);
  console.log('Unfamiliar PNG passed: read '+total+' INR, asked for date, retained text after reload, confirmed one linked entry.');
  await page.goto(publicUrl);
  await page.route('**/api/v1/counterfoil/**/verify*', (r) =>
    r.fulfill({ status: 503, body: 'Unavailable' }),
  );
  await page.reload();
  await page
    .getByRole('heading', { name: /Verification unavailable/i })
    .waitFor();
  assert.deepEqual(errors, []);
  console.log(
    'Passed all five workspaces at six viewport widths, solver, intake, dossier, QR and tamper workflows.',
  );
} catch (e) {
  console.error(logs.slice(-2500));
  throw e;
} finally {
  await browser?.close();
  if (api.exitCode === null) {
    if (process.platform === 'win32')
      spawnSync('taskkill', ['/PID', String(api.pid), '/T', '/F'], {
        windowsHide: true,
      });
    else api.kill();
  }
}
