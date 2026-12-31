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
        <div className="text-base-content/80 flex items-center gap-3 font-mono text-sm tracking-[0.25em] uppercase">
          <Image
            src="/logo.svg"
            alt=""
            width={40}
            height={40}
            className="rounded-xl grayscale"
            aria-hidden
          />
          BIOS Companion
        </div>
        <a
          href="https://github.com/hieudoanm/companion.bios.health"
          className="border-base-300 text-base-content/75 hover:border-base-content hover:text-base-content rounded-full border px-4 py-2 text-sm transition"
        >
          Source
        </a>
      </nav>

      <section className="grid gap-10 py-20 lg:grid-cols-[1.2fr_0.8fr] lg:items-center">
        <div>
          <div className="text-info font-mono text-sm">
            Independent · local-first · research only
          </div>
          <h1 className="text-base-content mt-5 max-w-4xl text-5xl font-semibold tracking-tight md:text-7xl">
            An open laboratory for neural dosing data.
          </h1>
          <p className="text-base-content/72 mt-6 max-w-3xl text-lg leading-8">
            BIOS Companion explores vagus nerve stimulation, cardiac responses, neural biomarkers,
            and dose-response optimization using public research data and inspectable open-source
            algorithms.
          </p>
          <div className="mt-8 flex flex-wrap gap-3">
            <a
              href="https://discover.pennsieve.io/datasets/349"
              className="bg-primary text-primary-content hover:bg-base-content rounded-full px-5 py-3 font-medium transition"
            >
              Explore the public dataset
            </a>
            <a
              href="https://sparc.science/datasets/325"
              className="border-base-300 text-base-content hover:border-base-content rounded-full border px-5 py-3 transition"
            >
              VNS calibrator simulation
            </a>
          </div>
        </div>
        <div className="panel rounded-3xl p-6">
          <div className="text-base-content/55 font-mono text-xs tracking-wide uppercase">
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
                <div className="border-base-content/25 text-base-content/75 flex h-9 w-9 items-center justify-center rounded-full border font-mono">
                  {index + 1}
                </div>
                <div className="bg-base-100/70 text-base-content border-base-content/8 rounded-lg border px-4 py-3">
                  {item}
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        {principles.map((principle) => (
          <article key={principle.title} className="panel rounded-2xl p-5">
            <h2 className="text-base-content text-lg font-medium">{principle.title}</h2>
            <p className="text-base-content/70 mt-3 text-sm leading-6">{principle.body}</p>
          </article>
        ))}
      </section>

      <section className="grid gap-8 py-16 lg:grid-cols-2">
        <div>
          <div className="text-base-content/60 font-mono text-sm">Architecture</div>
          <h2 className="text-base-content mt-3 text-3xl font-semibold">
            Built like a scientific instrument.
          </h2>
          <p className="text-base-content/72 mt-4 leading-7">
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
              className="border-base-300 flex items-center justify-between border-b py-3 last:border-0"
            >
              <span className="text-base-content/85 font-mono text-sm">{name}</span>
              <span className="text-base-content/65 text-sm">{role}</span>
            </div>
          ))}
        </div>
      </section>

      <section className="panel rounded-3xl p-6">
        <div className="text-warning font-mono text-sm">Safety and scope</div>
        <h2 className="text-base-content mt-3 text-2xl font-semibold">
          Research software, not a medical device.
        </h2>
        <p className="text-base-content/72 mt-4 max-w-5xl leading-7">
          BIOS Companion is independent community software. It is not affiliated with or endorsed by
          BIOS Health. It does not control stimulation hardware, does not make diagnostic or
          therapeutic claims, and must not be used to choose human stimulation parameters. The
          current public source dataset is porcine experimental data distributed under CC-BY-4.0.
        </p>
      </section>

      <footer className="text-base-content/50 py-10 text-sm">
        Independent open-source research software. Dataset attribution remains with the original
        authors.
      </footer>
    </main>
  );
}
