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
  // Slice 3: one confirmation gesture -> exactly one append, no repeat submit.
  const confirmPosts = [];
  page.on('request', (r) => {
    if (r.method() === 'POST' && r.url().endsWith('/api/v1/evidence/confirm'))
      confirmPosts.push(r.postDataJSON());
  });
  const ledgerBefore = await page.request
    .get(apiOrigin + '/api/v1/ledger')
    .then((r) => r.json());
  await page.getByRole('button', { name: /Confirm & Write/ }).click();
  await page.getByText(/Confirmed & sealed as counterfoil #/).waitFor();
  await page.waitForTimeout(400);
  assert.equal(confirmPosts.length, 1, 'confirmation must post exactly once');
  assert.equal(
    await page.getByRole('button', { name: /Confirm & Write/ }).count(),
    0,
    'the confirmed candidate must not offer a repeat submit',
  );
  await page.getByText(/cannot be confirmed again/).waitFor();
  // Slice 7: no stale post-confirmation state. The sealed candidate must not
  // still be presented as awaiting a merchant decision.
  await page.getByText('Inspect the processing steps').click();
  const steps = page.locator('.trace-steps');
  await steps.getByText(/Merchant confirmed this candidate/).waitFor();
  assert.equal(
    await steps.getByText('requires confirmation').count(),
    0,
    'a sealed candidate must not still ask for confirmation',
  );
  await page.getByText('Inspect the processing steps').click();
  const ledgerAfter = await page.request
    .get(apiOrigin + '/api/v1/ledger')
    .then((r) => r.json());
  assert.equal(ledgerAfter.entries.length, ledgerBefore.entries.length + 1);
  const sealedEntry = ledgerAfter.entries.at(-1);
  assert.ok(ledgerAfter.chain.valid);
  // A forced repeat request is rejected by the server, not silently ignored.
  const repeat = await page.request.post(apiOrigin + '/api/v1/evidence/confirm', {
    data: confirmPosts[0],
  });
  assert.equal(repeat.status(), 409);
  const ledgerAfterRepeat = await page.request
    .get(apiOrigin + '/api/v1/ledger')
    .then((r) => r.json());
  assert.equal(ledgerAfterRepeat.entries.length, ledgerAfter.entries.length);
  assert.equal(ledgerAfterRepeat.chain.valid, true);
  // The sealed card links straight to the appended ledger entry.
  await page.getByRole('button', { name: /Open sealed counterfoil/ }).click();
  await page
    .locator('.chain-record.selected')
    .filter({ hasText: '#' + sealedEntry.seq_no })
    .waitFor();
  await tab('Intake');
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
  await page.getByRole('button', { name: 'Review exact snapshot' }).click();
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
  // Slice 7: a policy response that arrives after the controls changed must be
  // discarded, and no figure may stay on screen that does not match the facts.
  await page.getByLabel('Policy question').fill('');
  let held = false;
  await page.route('**/api/v1/policy/evaluate', async (route) => {
    const body = route.request().postDataJSON();
    if (body.peril === 'fire' && !held) {
      held = true;
      await new Promise((r) => setTimeout(r, 1500));
    }
    await route.continue();
  });
  await page.getByLabel('Hypothetical peril').selectOption('fire');
  await page.locator('[data-stale-facts="true"]').waitFor();
  assert.equal(
    await page.getByText(/Hypothetical amount: ₹/).count(),
    0,
    'changing the facts must clear the previous result',
  );
  await page.getByRole('button', { name: /Run Z3 Proof/ }).click();
  // While that solve is held open, change the facts again.
  await page.getByLabel('Hypothetical peril').selectOption('customer_vehicle');
  await page.waitForTimeout(2500);
  assert.equal(
    await page.getByText(/Hypothetical amount: ₹/).count(),
    0,
    'a stale policy response must never be published after the facts changed',
  );
  await page.getByRole('button', { name: /Run Z3 Proof/ }).click();
  await page.getByText(/Hypothetical amount: ABSTAIN/).waitFor();
  assert.ok(held, 'the delayed policy response must have been exercised');
  await page.unroute('**/api/v1/policy/evaluate');
  // Slice 7: a solver failure is announced, not silently swallowed.
  await page.route('**/api/v1/policy/evaluate', (route) =>
    route.fulfill({
      status: 503,
      contentType: 'application/json',
      body: JSON.stringify({ detail: 'Solver unavailable' }),
    }),
  );
  await page.getByRole('button', { name: /Run Z3 Proof/ }).click();
  await page
    .locator('[role="alert"]')
    .filter({ hasText: 'Proof unavailable' })
    .waitFor();
  await page.unroute('**/api/v1/policy/evaluate');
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
  await page.getByRole('button', { name: 'Review exact snapshot' }).click();
  await page.locator('.dossier input').check();
  const pdfDownload = page.waitForEvent('download');
  await page.getByRole('button', {name:'Download PDF',exact:true}).click();
  assert.equal((await pdfDownload).suggestedFilename(), 'bahi-dossier.pdf');
  await page.getByRole('button', { name: 'Review exact snapshot' }).click();
  await page.locator('.dossier input').check();
  await page.getByRole('button', {name:'Queue in broker sandbox'}).click();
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
  // Slice 7: the active mobile tab is exposed to assistive technology.
  const mobileNav = page.locator('nav[aria-label="Mobile Navigation"]');
  await mobileNav.waitFor();
  assert.equal(
    await mobileNav.locator('button[aria-current="page"]').count(),
    1,
    'exactly one mobile tab must expose aria-current="page"',
  );
  assert.equal(
    (await mobileNav.locator('button[aria-current="page"]').innerText()).trim().split('\n')[0],
    'Ledger',
  );
  const chip = (pattern) => page.getByRole('button', { name: pattern });  await chip(/3\/4 purposes granted/).click();
  await page.locator('#consent-panel').waitFor();
  const stored = async () =>
    (await page.request.get(apiOrigin + '/api/v1/ledger')).json();
  await page.getByRole('button', { name: 'Revoke intake', exact: true }).click();
  await chip(/2\/4 purposes granted/).waitFor();
  assert.equal((await stored()).consent_status, 'revoked');
  await page.getByRole('button', { name: 'Grant intake', exact: true }).click();
  await chip(/3\/4 purposes granted/).waitFor();
  assert.equal((await stored()).consent_status, 'granted');
  const purposes = (await stored()).consent_purposes;
  assert.equal(purposes.external_inference, false);
  const history = await page.request
    .get(apiOrigin + '/api/v1/merchant/consent/history')
    .then((r) => r.json());
  assert.equal(history.append_only, true);
  const revisions = history.history.map((row) => row.revision);
  assert.deepEqual(revisions, [...revisions].sort((a, b) => a - b));
  assert.equal(new Set(revisions).size, revisions.length);
  assert.equal(history.history.at(-1).purpose, 'intake');
  assert.equal(history.history.at(-1).status, 'granted');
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
  // The unfamiliar-invoice screenshot uses a fixed, checked-in fixture, so the
  // pixels — and therefore the reading — are identical on every run.
  await page.setViewportSize({width:1440,height:980});
  await tab('Intake');
  const currentLedger = async () => (await page.request.get(apiOrigin+'/api/v1/ledger')).json();
  const before = await currentLedger();
  const reading = page.waitForResponse(r=>r.url().endsWith('/api/v1/evidence/upload'), {timeout:90000});
  // The documented control name from docs/demo-script.md, reading the checked-in
  // fixture through the same OCR path a judge would use.
  await page.getByRole('button',{name:/Held-out invoice/}).click();
  const draft = await (await reading).json();
  assert.equal(draft.candidate.amount_paise,9625000, JSON.stringify(draft));
  assert.match(draft.candidate.supplier_name,/Kadamba/i);
  assert.equal(draft.candidate.invoice_date,null);
  assert.equal(draft.review_state,'abstained');
  assert.equal((await currentLedger()).total_confirmed_stock_paise,before.total_confirmed_stock_paise);
  await page.reload();
  await page.getByText(/What DukaanTrace read/).waitFor();
  assert.ok((await page.locator('details pre').first().innerText()).includes('96,250.00'));
  await page.getByLabel('Invoice date').fill('2026-12-11');
  await page.getByLabel('Item description').fill('Corrugated sheets bundle');
  await snap('unfamiliar-bill-review');
  await page.getByRole('button',{name:/Confirm & Write/}).click();
  await page.getByText(/Confirmed & sealed/).waitFor();
  const after = await currentLedger();
  assert.equal(after.total_confirmed_stock_paise,before.total_confirmed_stock_paise+9625000);
  assert.equal(after.entries.length,before.entries.length+1);
  const entry = after.entries.find(e=>e.evidence_id===draft.evidence_id);
  assert.equal(entry.invoice_date,'2026-12-11');
  assert.equal(entry.evidence_digest,draft.content_digest);
  assert.ok(after.chain.valid);
  console.log('Held-out fixture passed: read 96250.00 INR, asked for date, retained text after reload, confirmed one linked entry.');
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
  console.log(
    'Intake confirmation appended exactly once; a forced repeat POST returned 409 with no extra ledger entry.',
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
