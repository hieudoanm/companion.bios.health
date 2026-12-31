import { AnatomySchematic } from '../components/AnatomySchematic';

const methodCards = [
  {
    title: 'ECG response is indirect',
    body: 'Heart-rate change is a physiological consequence of network activation, not a direct measurement of which vagus fiber populations were recruited. Direction, latency, magnitude, and recovery should be interpreted together.',
  },
  {
    title: 'Stimulation artifacts require caution',
    body: 'Large artifact transients can overlap with short-latency neural responses. Artifact timing alone does not establish fiber recruitment; inspect waveform morphology and signal quality before interpreting amplitudes.',
  },
  {
    title: 'The GP surface is a surrogate',
    body: 'Gaussian-process interpolation summarizes existing offline observations. Posterior uncertainty indicates where the model is weakly constrained; neither surface is new experimental evidence.',
  },
  {
    title: 'Optimization is offline only',
    body: 'Expected-improvement experiments evaluate a finite local response oracle. A proposed parameter pair is not a stimulation command and carries no safety or efficacy claim.',
  },
];

export function MethodsPage() {
  return (
    <div className="grid gap-5">
      <section className="scientific-panel rounded-xl p-5">
        <div className="mb-4 flex flex-col gap-3 lg:flex-row lg:items-end lg:justify-between">
          <div>
            <div className="font-mono text-xs tracking-wide text-teal-300 uppercase">
              Anatomy and interpretation
            </div>
            <h2 className="mt-2 text-2xl font-medium text-slate-50">
              Vagus–heart pathway orientation
            </h2>
            <p className="mt-2 max-w-3xl text-sm leading-6 text-slate-400">
              Simplified educational orientation for the public porcine experiment. It is not a
              scaled anatomical atlas and must not be used for surgical, stimulation, or clinical
              inference.
            </p>
          </div>
          <span className="rounded-full border border-amber-300/30 px-3 py-1 font-mono text-xs text-amber-200">
            porcine research data
          </span>
        </div>
        <AnatomySchematic />
      </section>

      <section className="grid gap-4 md:grid-cols-2">
        {methodCards.map((card) => (
          <article key={card.title} className="scientific-panel rounded-xl p-5">
            <h3 className="font-medium text-slate-100">{card.title}</h3>
            <p className="mt-3 text-sm leading-6 text-slate-300">{card.body}</p>
          </article>
        ))}
      </section>

      <section className="rounded-xl border border-amber-300/20 bg-amber-300/10 p-5">
        <h3 className="font-medium text-amber-100">Safety boundary</h3>
        <p className="mt-2 text-sm leading-6 text-amber-50">
          BIOS Companion is independent research and education software. It is not a medical device,
          does not control stimulation hardware, and does not provide diagnostic, therapeutic,
          clinical dosing, or human personalization recommendations.
        </p>
      </section>
    </div>
  );
}
