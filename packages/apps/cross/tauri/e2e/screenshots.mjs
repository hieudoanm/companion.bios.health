/**
 * E2E screenshot capture — renders the production Vite bundle (dist/) in
 * headless Chromium with deterministic API fixtures and saves desktop/mobile
 * PNGs into ../screenshots/desktop/ and ../screenshots/mobile/.
 *
 * Usage: pnpm e2e:screenshots   (run `pnpm build` first if dist/ is stale)
 */

import { createServer } from 'node:http';
import { mkdir, readFile, readdir, stat, unlink } from 'node:fs/promises';
import { extname, join, normalize, sep } from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright';

const ROOT = fileURLToPath(new URL('..', import.meta.url));
const DIST_DIR = join(ROOT, 'dist');
const SHOTS_DIR = join(ROOT, 'screenshots');
const FIXTURES_DIR = join(ROOT, 'e2e', 'fixtures');

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.mjs': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.webp': 'image/webp',
  '.ico': 'image/x-icon',
  '.woff': 'font/woff',
  '.woff2': 'font/woff2',
  '.txt': 'text/plain; charset=utf-8',
};

async function fixture(name) {
  return readFile(join(FIXTURES_DIR, name), 'utf8');
}

async function routeApi(page) {
  const datasets = await fixture('datasets.json');
  const trials = await fixture('trials.json');
  const doseResponse = await fixture('dose-response.json');
  const trialDetail = await fixture('trial-default.json');
  const optimization = await fixture('optimization.json');
  const source = await fixture('source.json');
  const benchmarks = await fixture('benchmarks.json');
  const report = await fixture('report.json');
  const trialsCsv = await fixture('trials.csv');
  const multiseedBenchmarks = await fixture('benchmarks-multiseed.json');
  const pennsieveCache = await fixture('pennsieve-cache.json');
  const responseSurface = await fixture('response-surface.json');
  const experiments = await fixture('experiments.json');
  const experiment = await fixture('experiment.json');
  const experimentStepsCsv = await fixture('experiment-steps.csv');
  const benchmarksCsv = await fixture('benchmarks.csv');
  const pennsieveIndex = await fixture('pennsieve-index.json');
  const pennsieveHdf5Files = await fixture('pennsieve-hdf5-files.json');
  const jobs = await fixture('jobs.json');
  const reportSvg = await fixture('report.svg');
  const reportPdf = await readFile(join(FIXTURES_DIR, 'report.pdf'));
  const firstJob = JSON.stringify(JSON.parse(jobs)[0]);

  await page.route('http://127.0.0.1:8000/api/**', async (route) => {
    const request = route.request();
    const pathname = new URL(request.url()).pathname;
    let body = null;
    if (request.method() === 'POST' && pathname === '/api/optimization/bayesian') {
      body = optimization;
    } else if (request.method() === 'POST' && pathname === '/api/experiments/optimization') {
      body = experiment;
    } else if (request.method() === 'GET' && pathname === '/api/datasets') {
      body = datasets;
    } else if (request.method() === 'GET' && pathname === '/api/datasets/demo/trials') {
      body = trials;
    } else if (request.method() === 'GET' && pathname.startsWith('/api/datasets/demo/trials/')) {
      body = trialDetail;
    } else if (request.method() === 'GET' && pathname === '/api/datasets/demo/dose-response') {
      body = doseResponse;
    } else if (request.method() === 'GET' && pathname === '/api/datasets/demo/response-surface') {
      body = responseSurface;
    } else if (request.method() === 'GET' && pathname === '/api/datasets/demo/source') {
      body = source;
    } else if (request.method() === 'GET' && pathname === '/api/datasets/demo/benchmarks') {
      body = benchmarks;
    } else if (
      request.method() === 'GET' &&
      pathname === '/api/datasets/demo/benchmarks/multiseed'
    ) {
      body = multiseedBenchmarks;
    } else if (request.method() === 'GET' && pathname === '/api/datasets/pennsieve/cache') {
      body = pennsieveCache;
    } else if (
      (request.method() === 'GET' || request.method() === 'POST') &&
      pathname === '/api/datasets/pennsieve/index'
    ) {
      body = pennsieveIndex;
    } else if (request.method() === 'GET' && pathname === '/api/datasets/pennsieve/hdf5-files') {
      body = pennsieveHdf5Files;
    } else if (request.method() === 'GET' && pathname === '/api/jobs') {
      body = jobs;
    } else if (request.method() === 'POST' && pathname === '/api/jobs/pennsieve-import') {
      body = firstJob;
    } else if (
      request.method() === 'GET' &&
      pathname.startsWith('/api/jobs/') &&
      !pathname.endsWith('/cancel')
    ) {
      body = firstJob;
    } else if (
      request.method() === 'POST' &&
      pathname.startsWith('/api/jobs/') &&
      pathname.endsWith('/cancel')
    ) {
      body = firstJob;
    } else if (request.method() === 'GET' && pathname === '/api/experiments') {
      body = experiments;
    } else if (
      request.method() === 'GET' &&
      pathname.startsWith('/api/experiments/') &&
      pathname.endsWith('/steps.csv')
    ) {
      await route.fulfill({
        status: 200,
        contentType: 'text/csv; charset=utf-8',
        body: experimentStepsCsv,
      });
      return;
    } else if (request.method() === 'GET' && pathname.startsWith('/api/experiments/')) {
      body = experiment;
    } else if (request.method() === 'GET' && pathname === '/api/export/report.json') {
      body = report;
    } else if (request.method() === 'GET' && pathname === '/api/export/report.svg') {
      await route.fulfill({ status: 200, contentType: 'image/svg+xml', body: reportSvg });
      return;
    } else if (request.method() === 'GET' && pathname === '/api/export/report.pdf') {
      await route.fulfill({
        status: 200,
        contentType: 'application/pdf',
        body: reportPdf,
      });
      return;
    } else if (request.method() === 'GET' && pathname === '/api/export/trials.csv') {
      await route.fulfill({ status: 200, contentType: 'text/csv; charset=utf-8', body: trialsCsv });
      return;
    } else if (request.method() === 'GET' && pathname === '/api/export/benchmarks.csv') {
      await route.fulfill({
        status: 200,
        contentType: 'text/csv; charset=utf-8',
        body: benchmarksCsv,
      });
      return;
    }

    if (body === null) {
      await route.fulfill({ status: 404, contentType: 'application/json', body: '{}' });
      return;
    }
    await route.fulfill({ status: 200, contentType: 'application/json', body });
  });
}

async function resolveFile(urlPath) {
  let file = normalize(join(DIST_DIR, decodeURIComponent(urlPath)));
  if (file !== DIST_DIR && !file.startsWith(`${DIST_DIR}${sep}`)) return null;
  const fileStat = await stat(file).catch(() => null);
  if (fileStat?.isDirectory()) file = join(file, 'index.html');
  return (await stat(file).catch(() => null))?.isFile() ? file : null;
}

function serve() {
  return new Promise((resolve) => {
    const server = createServer(async (req, res) => {
      const file = await resolveFile(new URL(req.url ?? '/', 'http://localhost').pathname);
      if (!file) {
        res.writeHead(404).end('not found');
        return;
      }
      res.writeHead(200, {
        'content-type': MIME[extname(file)] ?? 'application/octet-stream',
        'cache-control': 'no-store',
      });
      res.end(await readFile(file));
    });
    server.listen(0, '127.0.0.1', () => resolve(server));
  });
}

async function openApp(browser, base, options) {
  const context = await browser.newContext(options);
  const page = await context.newPage();
  await routeApi(page);
  const response = await page.goto(base, { waitUntil: 'networkidle' });
  if (!response?.ok()) throw new Error(`${base} → HTTP ${response?.status()}`);
  await page.getByRole('button', { name: 'Dataset' }).waitFor();
  await page.waitForTimeout(500);
  return { context, page };
}

async function capture(page, file, options = {}) {
  await page.waitForTimeout(250);
  await page.screenshot({ path: join(SHOTS_DIR, file), ...options });
  console.log(`saved screenshots/${file}`);
}

if (!(await stat(DIST_DIR).catch(() => null))?.isDirectory()) {
  throw new Error(`production bundle not found at ${DIST_DIR}; run pnpm build first`);
}

await mkdir(join(SHOTS_DIR, 'desktop'), { recursive: true });
await mkdir(join(SHOTS_DIR, 'mobile'), { recursive: true });
for (const directory of ['desktop', 'mobile']) {
  const outputDirectory = join(SHOTS_DIR, directory);
  for (const file of await readdir(outputDirectory)) {
    if (file.endsWith('.png')) await unlink(join(outputDirectory, file));
  }
}
const server = await serve();
const base = `http://127.0.0.1:${server.address().port}`;
const browser = await chromium.launch();

try {
  const desktop = await openApp(browser, base, {
    viewport: { width: 1600, height: 980 },
    deviceScaleFactor: 2,
  });
  await capture(desktop.page, 'desktop/00-dataset.png');
  await capture(desktop.page, 'desktop/01-dataset-full.png', { fullPage: true });
  await desktop.page.getByText('Pennsieve acquisition cache').scrollIntoViewIfNeeded();
  await capture(desktop.page, 'desktop/02-dataset-acquisition.png');
  await desktop.page.getByText('import completed').scrollIntoViewIfNeeded();
  await capture(desktop.page, 'desktop/03-dataset-index-jobs.png');
  await desktop.page.getByText('Local data source').scrollIntoViewIfNeeded();
  await capture(desktop.page, 'desktop/04-dataset-report-exports.png');
  await desktop.page.evaluate(() => window.scrollTo(0, 0));

  await desktop.page.getByRole('button', { name: 'Signals' }).click();
  await desktop.page.getByText('R peaks', { exact: true }).waitFor();
  await desktop.page.locator('canvas').first().waitFor();
  await desktop.page.waitForTimeout(500);
  await capture(desktop.page, 'desktop/05-signals.png');
  await capture(desktop.page, 'desktop/06-signals-interactive-full.png', { fullPage: true });

  await desktop.page.getByRole('button', { name: 'Dose response' }).click();
  await desktop.page.locator('button[title]').first().click();
  await capture(desktop.page, 'desktop/07-dose-response.png');
  await desktop.page.getByRole('button', { name: 'Neural amplitude', exact: true }).click();
  await capture(desktop.page, 'desktop/08-dose-neural.png');
  await desktop.page.getByRole('button', { name: 'GP mean', exact: true }).click();
  await capture(desktop.page, 'desktop/09-dose-gp-mean.png');
  await desktop.page.getByRole('button', { name: 'Uncertainty', exact: true }).click();
  await capture(desktop.page, 'desktop/10-dose-uncertainty.png');
  await desktop.page.getByRole('button', { name: 'Acquisition', exact: true }).click();
  await capture(desktop.page, 'desktop/11-dose-acquisition.png');
  await desktop.page.getByRole('button', { name: '3D GP mean', exact: true }).click();
  await desktop.page.getByText('rotate by dragging', { exact: false }).waitFor();
  await desktop.page.waitForTimeout(1500);
  await capture(desktop.page, 'desktop/12-dose-gp-3d.png');
  await desktop.page.getByRole('button', { name: '3D uncertainty', exact: true }).click();
  await desktop.page
    .getByText('Three-dimensional posterior standard deviation', {
      exact: false,
    })
    .waitFor();
  await desktop.page.waitForTimeout(1500);
  await capture(desktop.page, 'desktop/13-dose-uncertainty-3d.png');

  await desktop.page.getByRole('button', { name: 'Optimizer' }).click();
  await desktop.page.getByText('Prediction trace').waitFor();
  await capture(desktop.page, 'desktop/14-optimizer.png');
  await desktop.page.getByRole('button', { name: 'Propose next dose' }).click();
  await desktop.page.getByText('predicted mean:', { exact: false }).waitFor();
  await capture(desktop.page, 'desktop/15-optimizer-proposal.png');
  await desktop.page
    .getByText('Oracle evaluations and best-so-far response')
    .scrollIntoViewIfNeeded();
  await capture(desktop.page, 'desktop/16-optimizer-episode-chart.png');
  await desktop.page.getByText('Prediction trace').scrollIntoViewIfNeeded();
  await capture(desktop.page, 'desktop/17-optimizer-prediction-trace.png');
  await desktop.page.getByText('Experiment journal').scrollIntoViewIfNeeded();
  await capture(desktop.page, 'desktop/18-optimizer-journal.png');
  await desktop.page.evaluate(() => window.scrollTo(0, 0));

  await desktop.page.getByRole('button', { name: 'Benchmarks' }).click();
  await desktop.page.getByText('Simple regret by oracle evaluation').waitFor();
  await desktop.page.waitForTimeout(500);
  await capture(desktop.page, 'desktop/19-benchmarks.png');
  await capture(desktop.page, 'desktop/20-benchmarks-full.png', { fullPage: true });
  await desktop.page.getByText('Evaluation traces').scrollIntoViewIfNeeded();
  await capture(desktop.page, 'desktop/21-benchmarks-table.png');
  await desktop.page.getByText('Multi-seed robustness').scrollIntoViewIfNeeded();
  await capture(desktop.page, 'desktop/22-benchmarks-multiseed.png');
  await desktop.page.getByRole('button', { name: 'Methods' }).click();
  await desktop.page.evaluate(() => window.scrollTo(0, 0));
  await desktop.page.getByText('Vagus–heart pathway orientation').waitFor();
  await desktop.page.waitForTimeout(500);
  await capture(desktop.page, 'desktop/23-methods-anatomy.png');
  await capture(desktop.page, 'desktop/24-methods-full.png', { fullPage: true });
  await desktop.context.close();

  const mobile = await openApp(browser, base, {
    viewport: { width: 390, height: 844 },
    deviceScaleFactor: 2,
    isMobile: true,
    hasTouch: true,
  });
  await capture(mobile.page, 'mobile/00-dataset.png');
  await capture(mobile.page, 'mobile/01-dataset-full.png', { fullPage: true });
  await mobile.page.getByText('Pennsieve acquisition cache').scrollIntoViewIfNeeded();
  await capture(mobile.page, 'mobile/02-dataset-acquisition.png');
  await mobile.page.getByText('import completed').scrollIntoViewIfNeeded();
  await capture(mobile.page, 'mobile/03-dataset-index-jobs.png');
  await mobile.page.getByRole('button', { name: 'Signals' }).click();
  await mobile.page.getByText('R peaks', { exact: true }).waitFor();
  await mobile.page.waitForTimeout(500);
  await capture(mobile.page, 'mobile/04-signals.png');
  await capture(mobile.page, 'mobile/05-signals-full.png', { fullPage: true });
  await mobile.page.getByRole('button', { name: 'Dose response' }).click();
  await mobile.page.waitForTimeout(500);
  await capture(mobile.page, 'mobile/06-dose-response.png');
  await mobile.page.getByRole('button', { name: 'Uncertainty', exact: true }).click();
  await capture(mobile.page, 'mobile/07-dose-uncertainty.png');
  await mobile.page.getByRole('button', { name: '3D GP mean', exact: true }).click();
  await mobile.page.getByText('rotate by dragging', { exact: false }).waitFor();
  await mobile.page.waitForTimeout(1500);
  await capture(mobile.page, 'mobile/08-dose-gp-3d.png');
  await mobile.page.getByRole('button', { name: 'Optimizer' }).click();
  await mobile.page.getByText('Prediction trace').waitFor();
  await mobile.page.getByRole('button', { name: 'Propose next dose' }).click();
  await mobile.page.getByText('predicted mean:', { exact: false }).waitFor();
  await capture(mobile.page, 'mobile/09-optimizer.png');
  await capture(mobile.page, 'mobile/10-optimizer-full.png', { fullPage: true });
  await mobile.page.getByText('Experiment journal').scrollIntoViewIfNeeded();
  await capture(mobile.page, 'mobile/11-optimizer-journal.png');
  await mobile.page.getByRole('button', { name: 'Benchmarks' }).click();
  await mobile.page.getByText('Simple regret by oracle evaluation').waitFor();
  await mobile.page.waitForTimeout(500);
  await capture(mobile.page, 'mobile/12-benchmarks.png');
  await capture(mobile.page, 'mobile/13-benchmarks-full.png', { fullPage: true });
  await mobile.page.getByRole('button', { name: 'Methods' }).click();
  await mobile.page.evaluate(() => window.scrollTo(0, 0));
  await mobile.page.getByText('Vagus–heart pathway orientation').waitFor();
  await mobile.page.waitForTimeout(500);
  await capture(mobile.page, 'mobile/14-methods-anatomy.png');
  await capture(mobile.page, 'mobile/15-methods-full.png', { fullPage: true });
  await mobile.context.close();
} finally {
  await browser.close();
  server.close();
}
