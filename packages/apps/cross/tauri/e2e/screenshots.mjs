/**
 * E2E screenshot capture — renders the production Vite bundle (dist/) in
 * headless Chromium with deterministic API fixtures and saves desktop/mobile
 * PNGs into ../screenshots/.
 *
 * Usage: pnpm e2e:screenshots   (run `pnpm build` first if dist/ is stale)
 */

import { createServer } from 'node:http';
import { mkdir, readFile, stat } from 'node:fs/promises';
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

await mkdir(SHOTS_DIR, { recursive: true });
const server = await serve();
const base = `http://127.0.0.1:${server.address().port}`;
const browser = await chromium.launch();

try {
  const desktop = await openApp(browser, base, {
    viewport: { width: 1600, height: 980 },
    deviceScaleFactor: 2,
  });
  await capture(desktop.page, '00-dataset-desktop.png');
  await capture(desktop.page, '08-dataset-full-desktop.png', { fullPage: true });
  await desktop.page.getByText('Pennsieve acquisition cache').scrollIntoViewIfNeeded();
  await capture(desktop.page, '09-dataset-acquisition-desktop.png');
  await desktop.page.getByText('import completed').scrollIntoViewIfNeeded();
  await capture(desktop.page, '30-dataset-index-jobs-desktop.png');
  await desktop.page.getByText('Local data source').scrollIntoViewIfNeeded();
  await capture(desktop.page, '31-dataset-report-exports-desktop.png');
  await desktop.page.evaluate(() => window.scrollTo(0, 0));

  await desktop.page.getByRole('button', { name: 'Signals' }).click();
  await desktop.page.getByText('R peaks', { exact: true }).waitFor();
  await desktop.page.locator('canvas').first().waitFor();
  await desktop.page.waitForTimeout(500);
  await capture(desktop.page, '01-signals-desktop.png');
  await capture(desktop.page, '32-signals-interactive-full-desktop.png', { fullPage: true });

  await desktop.page.getByRole('button', { name: 'Dose response' }).click();
  await desktop.page.locator('button[title]').first().click();
  await capture(desktop.page, '02-dose-response-desktop.png');
  await desktop.page.getByRole('button', { name: 'Neural amplitude', exact: true }).click();
  await capture(desktop.page, '18-dose-neural-desktop.png');
  await desktop.page.getByRole('button', { name: 'GP mean', exact: true }).click();
  await capture(desktop.page, '19-dose-gp-mean-desktop.png');
  await desktop.page.getByRole('button', { name: 'Uncertainty', exact: true }).click();
  await capture(desktop.page, '20-dose-uncertainty-desktop.png');
  await desktop.page.getByRole('button', { name: 'Acquisition', exact: true }).click();
  await capture(desktop.page, '21-dose-acquisition-desktop.png');
  await desktop.page.getByRole('button', { name: '3D GP mean', exact: true }).click();
  await desktop.page.getByText('rotate by dragging', { exact: false }).waitFor();
  await desktop.page.waitForTimeout(1500);
  await capture(desktop.page, '33-dose-gp-3d-desktop.png');
  await desktop.page.getByRole('button', { name: '3D uncertainty', exact: true }).click();
  await desktop.page.getByText('Three-dimensional posterior standard deviation', {
    exact: false,
  }).waitFor();
  await desktop.page.waitForTimeout(1500);
  await capture(desktop.page, '34-dose-uncertainty-3d-desktop.png');

  await desktop.page.getByRole('button', { name: 'Optimizer' }).click();
  await desktop.page.getByText('Prediction trace').waitFor();
  await capture(desktop.page, '03-optimizer-desktop.png');
  await desktop.page.getByRole('button', { name: 'Propose next dose' }).click();
  await desktop.page.getByText('predicted mean:', { exact: false }).waitFor();
  await capture(desktop.page, '04-optimizer-proposal-desktop.png');
  await desktop.page
    .getByText('Oracle evaluations and best-so-far response')
    .scrollIntoViewIfNeeded();
  await capture(desktop.page, '22-optimizer-episode-chart-desktop.png');
  await desktop.page.getByText('Prediction trace').scrollIntoViewIfNeeded();
  await capture(desktop.page, '23-optimizer-prediction-trace-desktop.png');
  await desktop.page.getByText('Experiment journal').scrollIntoViewIfNeeded();
  await capture(desktop.page, '24-optimizer-journal-desktop.png');
  await desktop.page.evaluate(() => window.scrollTo(0, 0));

  await desktop.page.getByRole('button', { name: 'Benchmarks' }).click();
  await desktop.page.getByText('Simple regret by oracle evaluation').waitFor();
  await desktop.page.waitForTimeout(500);
  await capture(desktop.page, '05-benchmarks-desktop.png');
  await capture(desktop.page, '06-benchmarks-full-desktop.png', { fullPage: true });
  await desktop.page.getByText('Evaluation traces').scrollIntoViewIfNeeded();
  await capture(desktop.page, '07-benchmarks-table-desktop.png');
  await desktop.page.getByText('Multi-seed robustness').scrollIntoViewIfNeeded();
  await capture(desktop.page, '15-benchmarks-multiseed-desktop.png');
  await desktop.page.getByRole('button', { name: 'Methods' }).click();
  await desktop.page.getByText('Vagus–heart pathway orientation').waitFor();
  await desktop.page.waitForTimeout(500);
  await capture(desktop.page, '35-methods-anatomy-desktop.png');
  await capture(desktop.page, '36-methods-full-desktop.png', { fullPage: true });
  await desktop.context.close();

  const mobile = await openApp(browser, base, {
    viewport: { width: 390, height: 844 },
    deviceScaleFactor: 2,
    isMobile: true,
    hasTouch: true,
  });
  await capture(mobile.page, '10-dataset-mobile.png');
  await capture(mobile.page, '25-dataset-full-mobile.png', { fullPage: true });
  await mobile.page.getByText('import completed').scrollIntoViewIfNeeded();
  await capture(mobile.page, '37-dataset-index-jobs-mobile.png');
  await mobile.page.getByRole('button', { name: 'Signals' }).click();
  await mobile.page.getByText('R peaks', { exact: true }).waitFor();
  await mobile.page.waitForTimeout(500);
  await capture(mobile.page, '11-signals-mobile.png');
  await capture(mobile.page, '26-signals-full-mobile.png', { fullPage: true });
  await mobile.page.getByRole('button', { name: 'Dose response' }).click();
  await mobile.page.waitForTimeout(500);
  await capture(mobile.page, '12-dose-response-mobile.png');
  await mobile.page.getByRole('button', { name: 'Uncertainty', exact: true }).click();
  await capture(mobile.page, '27-dose-uncertainty-mobile.png');
  await mobile.page.getByRole('button', { name: '3D GP mean', exact: true }).click();
  await mobile.page.getByText('rotate by dragging', { exact: false }).waitFor();
  await mobile.page.waitForTimeout(1500);
  await capture(mobile.page, '38-dose-gp-3d-mobile.png');
  await mobile.page.getByRole('button', { name: 'Optimizer' }).click();
  await mobile.page.getByText('Prediction trace').waitFor();
  await mobile.page.getByRole('button', { name: 'Propose next dose' }).click();
  await mobile.page.getByText('predicted mean:', { exact: false }).waitFor();
  await capture(mobile.page, '13-optimizer-mobile.png');
  await capture(mobile.page, '28-optimizer-full-mobile.png', { fullPage: true });
  await mobile.page.getByText('Experiment journal').scrollIntoViewIfNeeded();
  await capture(mobile.page, '29-optimizer-journal-mobile.png');
  await mobile.page.getByRole('button', { name: 'Benchmarks' }).click();
  await mobile.page.getByText('Simple regret by oracle evaluation').waitFor();
  await mobile.page.waitForTimeout(500);
  await capture(mobile.page, '14-benchmarks-mobile.png');
  await capture(mobile.page, '16-benchmarks-full-mobile.png', { fullPage: true });
  await mobile.page.getByRole('button', { name: 'Dataset' }).click();
  await mobile.page.getByText('Pennsieve acquisition cache').scrollIntoViewIfNeeded();
  await capture(mobile.page, '17-dataset-acquisition-mobile.png');
  await mobile.page.getByRole('button', { name: 'Methods' }).click();
  await mobile.page.getByText('Vagus–heart pathway orientation').waitFor();
  await mobile.page.waitForTimeout(500);
  await capture(mobile.page, '39-methods-anatomy-mobile.png');
  await capture(mobile.page, '40-methods-full-mobile.png', { fullPage: true });
  await mobile.context.close();
} finally {
  await browser.close();
  server.close();
}
