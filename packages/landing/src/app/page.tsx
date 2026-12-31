import Image from 'next/image';
const principles = [
  {
    title: 'Local-first',
    body: 'Pennsieve inventory/cache tooling, source-HDF5 normalization, dataset indexing, analysis, visualization, reports, and optimizer experiments run without accounts, telemetry, or cloud processing.',
  },
  {
    title: 'Transparent biomarkers',
    body: 'ECG and neural-response measurements are implemented in inspectable Python rather than opaque proprietary inference.',
  },
  {
    title: 'Dose-response structure',
    body: 'Frequency × current heatmaps and Gaussian-process surfaces make stimulation-parameter response structure visible and comparable.',
  },
  {
    title: 'Optimization sandbox',
    body: 'Gaussian-process surrogates, 2D/3D uncertainty visualization, persistent experiment journals, and deterministic multi-seed regret benchmarks provide a safe offline playground for dose-optimization ideas.',
  },
];

const layers = [
  ['React + TypeScript', 'scientific workbench'],
  ['FastAPI + Pydantic', 'local analysis service'],
  ['NumPy + SciPy', 'signal processing'],
  ['scikit-learn', 'Gaussian-process response models'],
  ['Tauri', 'cross-platform application shell'],
];

export default function Home() {
  return (
    <main className="mx-auto max-w-7xl px-6 py-8">
      <nav className="flex items-center justify-between">
        <div className="flex items-center gap-3 font-mono text-sm tracking-[0.25em] text-teal-300 uppercase">
          <Image src="/logo.svg" alt="" width={40} height={40} className="rounded-xl" aria-hidden />
          BIOS Companion
        </div>
        <a
          href="https://github.com/hieudoanm/companion.bios.health"
          className="rounded-full border border-slate-700 px-4 py-2 text-sm text-slate-200 transition hover:border-teal-300 hover:text-teal-200"
        >
          Source
        </a>
      </nav>

      <section className="grid gap-10 py-20 lg:grid-cols-[1.2fr_0.8fr] lg:items-center">
        <div>
          <div className="font-mono text-sm text-teal-300">
            Independent · local-first · research only
          </div>
          <h1 className="mt-5 max-w-4xl text-5xl font-semibold tracking-tight text-slate-50 md:text-7xl">
            An open laboratory for neural dosing data.
          </h1>
          <p className="mt-6 max-w-3xl text-lg leading-8 text-slate-300">
            BIOS Companion explores vagus nerve stimulation, cardiac responses, neural biomarkers,
            and dose-response optimization using public research data and inspectable open-source
            algorithms.
          </p>
          <div className="mt-8 flex flex-wrap gap-3">
            <a
              href="https://discover.pennsieve.io/datasets/349"
              className="rounded-full bg-teal-300 px-5 py-3 font-medium text-slate-950"
            >
              Explore the public dataset
            </a>
            <a
              href="https://sparc.science/datasets/325"
              className="rounded-full border border-slate-600 px-5 py-3 text-slate-100"
            >
              VNS calibrator simulation
            </a>
          </div>
        </div>
        <div className="panel rounded-3xl p-6">
          <div className="font-mono text-xs tracking-wide text-slate-400 uppercase">
            Signal path
          </div>
          <div className="mt-5 grid gap-3">
            {[
              'VNS parameters',
              'neural recruitment',
              'ECG response',
              'response surface',
              'dose proposal',
              'benchmarked evidence',
            ].map((item, index) => (
              <div key={item} className="flex items-center gap-3">
                <div className="flex h-9 w-9 items-center justify-center rounded-full border border-teal-300/40 font-mono text-teal-200">
                  {index + 1}
                </div>
                <div className="rounded-lg bg-slate-950/70 px-4 py-3 text-slate-100">{item}</div>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        {principles.map((principle) => (
          <article key={principle.title} className="panel rounded-2xl p-5">
            <h2 className="text-lg font-medium text-slate-50">{principle.title}</h2>
            <p className="mt-3 text-sm leading-6 text-slate-300">{principle.body}</p>
          </article>
        ))}
      </section>

      <section className="grid gap-8 py-16 lg:grid-cols-2">
        <div>
          <div className="font-mono text-sm text-teal-300">Architecture</div>
          <h2 className="mt-3 text-3xl font-semibold text-slate-50">
            Built like a scientific instrument.
          </h2>
          <p className="mt-4 leading-7 text-slate-300">
            The project follows the architecture suggested by modern neuromodulation products: a
            TypeScript scientific interface, an async Python analysis layer, explicit data
            contracts, reproducible local storage, versioned HDF5 exchange artifacts, real
            source-data indexing/normalization, background jobs, persistent experiment evidence,
            CSV/JSON/SVG/PDF reports, anatomy/methods guidance, and testable optimization
            primitives.
          </p>
        </div>
        <div className="panel rounded-2xl p-5">
          {layers.map(([name, role]) => (
            <div
              key={name}
              className="flex items-center justify-between border-b border-slate-800 py-3 last:border-0"
            >
              <span className="font-mono text-sm text-teal-200">{name}</span>
              <span className="text-sm text-slate-300">{role}</span>
            </div>
          ))}
        </div>
      </section>

      <section className="panel rounded-3xl p-6">
        <div className="font-mono text-sm text-amber-300">Safety and scope</div>
        <h2 className="mt-3 text-2xl font-semibold text-slate-50">
          Research software, not a medical device.
        </h2>
        <p className="mt-4 max-w-5xl leading-7 text-slate-300">
          BIOS Companion is independent community software. It is not affiliated with or endorsed by
          BIOS Health. It does not control stimulation hardware, does not make diagnostic or
          therapeutic claims, and must not be used to choose human stimulation parameters. The
          current public source dataset is porcine experimental data distributed under CC-BY-4.0.
        </p>
      </section>

      <footer className="py-10 text-sm text-slate-500">
        Independent open-source research software. Dataset attribution remains with the original
        authors.
      </footer>
    </main>
  );
}
