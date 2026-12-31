import { useEffect, useState } from 'react';
import { BenchmarkChart } from '../components/BenchmarkChart';
import { MetricCard } from '../components/MetricCard';
import { api } from '../lib/api';
import type { BenchmarkReport } from '../types';

function formatStrategy(strategy: string): string {
  if (strategy === 'gp-expected-improvement') return 'GP expected improvement';
  return strategy;
}

export function BenchmarkPage() {
  const [report, setReport] = useState<BenchmarkReport | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    api
      .benchmarks()
      .then((nextReport) => {
        if (!cancelled) setReport(nextReport);
      })
      .catch((cause: unknown) => {
        if (!cancelled) {
          setError(cause instanceof Error ? cause.message : 'failed to load benchmark report');
        }
      });
    return () => {
      cancelled = true;
    };
  }, []);

  if (error) {
    return (
      <div className="scientific-panel rounded-xl border-red-400/30 p-8 text-red-200">{error}</div>
    );
  }
  if (!report) {
    return <div className="scientific-panel rounded-xl p-8 text-slate-300">Loading benchmark…</div>;
  }

  const gp = report.strategies.find((strategy) => strategy.strategy === 'gp-expected-improvement');

  return (
    <div className="grid grid-cols-1 gap-5 xl:grid-cols-[1fr_24rem]">
      <div className="grid min-w-0 gap-5">
        <section className="scientific-panel rounded-xl p-6">
          <div className="flex flex-col gap-4 md:flex-row md:items-start md:justify-between">
            <div>
              <div className="font-mono text-xs tracking-wide text-teal-300 uppercase">
                Offline oracle benchmark
              </div>
              <h2 className="mt-2 text-xl font-medium text-slate-50">Search-strategy comparison</h2>
              <p className="mt-2 max-w-3xl text-sm leading-6 text-slate-300">
                Grid search, seeded random search, and Gaussian-process expected improvement each
                reveal up to {report.budget} cells from the subject-averaged demo response surface.
                This benchmark compares sample efficiency without interacting with stimulation
                hardware.
              </p>
            </div>
            <div className="flex shrink-0 flex-wrap gap-2">
              <a
                href={api.exportUrl('/api/export/report.json')}
                className="rounded-full border border-teal-300/50 px-4 py-2 text-sm text-teal-200 hover:bg-teal-300 hover:text-slate-950"
              >
                JSON report
              </a>
              <a
                href={api.exportUrl('/api/export/trials.csv')}
                className="rounded-full border border-slate-600 px-4 py-2 text-sm text-slate-300 hover:border-teal-300 hover:text-teal-200"
              >
                Trial CSV
              </a>
            </div>
          </div>
          <div className="mt-6 grid gap-4 md:grid-cols-3">
            <MetricCard
              label="True optimum"
              value={`${report.optimum_response_bpm.toFixed(1)} bpm`}
              detail={`${report.optimum_frequency_hz} Hz · ${report.optimum_current_ma} mA`}
            />
            <MetricCard
              label="GP evaluations to optimum"
              value={gp ? String(gp.evaluations_to_best) : '—'}
              detail="including initial seed evaluations"
            />
            <MetricCard
              label="Budget"
              value={String(report.budget)}
              detail={`${report.schema_version}`}
            />
          </div>
        </section>

        <BenchmarkChart strategies={report.strategies} />

        <section className="scientific-panel min-w-0 overflow-hidden rounded-xl p-5">
          <h3 className="text-lg font-medium text-slate-100">Evaluation traces</h3>
          <div className="mt-4 overflow-x-auto">
            <table className="w-full min-w-[48rem] text-left text-sm">
              <thead className="text-xs tracking-wide text-slate-500 uppercase">
                <tr>
                  <th className="py-2 pr-4">Strategy</th>
                  <th className="py-2 pr-4">Best response</th>
                  <th className="py-2 pr-4">Best parameters</th>
                  <th className="py-2 pr-4">Evaluations to best</th>
                  <th className="py-2 pr-4">Final regret</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800">
                {report.strategies.map((strategy) => (
                  <tr key={strategy.strategy}>
                    <td className="py-3 pr-4 text-slate-100">
                      {formatStrategy(strategy.strategy)}
                    </td>
                    <td className="py-3 pr-4 font-mono text-teal-200">
                      {strategy.best_response_bpm.toFixed(2)} bpm
                    </td>
                    <td className="py-3 pr-4 font-mono text-slate-300">
                      {strategy.best_frequency_hz} Hz · {strategy.best_current_ma} mA
                    </td>
                    <td className="py-3 pr-4 font-mono text-slate-300">
                      {strategy.evaluations_to_best}
                    </td>
                    <td className="py-3 pr-4 font-mono text-slate-300">
                      {strategy.final_regret_bpm.toFixed(2)} bpm
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      </div>

      <aside className="scientific-panel h-fit rounded-xl p-5">
        <h3 className="text-lg font-medium text-slate-100">GP trace detail</h3>
        {gp ? (
          <ol className="mt-4 grid gap-2">
            {gp.steps.map((step) => (
              <li
                key={step.step}
                className="rounded-lg border border-slate-800 bg-slate-950/60 p-3 font-mono text-xs text-slate-300"
              >
                <div className="flex justify-between gap-3">
                  <span className="text-teal-200">#{step.step}</span>
                  <span>
                    {step.frequency_hz} Hz · {step.current_ma} mA
                  </span>
                </div>
                <div className="mt-1 flex justify-between gap-3">
                  <span>response {step.response_bpm.toFixed(1)} bpm</span>
                  <span>regret {step.simple_regret_bpm.toFixed(1)}</span>
                </div>
              </li>
            ))}
          </ol>
        ) : null}
        <p className="mt-5 text-xs leading-5 text-slate-500">
          Expected improvement balances predicted response and surrogate uncertainty. The initial
          two cells are deterministic seed evaluations and count toward the total budget.
        </p>
      </aside>
    </div>
  );
}
