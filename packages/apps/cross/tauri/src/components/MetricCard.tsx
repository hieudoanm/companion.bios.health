interface MetricCardProps {
  label: string;
  value: string;
  detail?: string;
}

export function MetricCard({ label, value, detail }: MetricCardProps) {
  return (
    <div className="scientific-panel rounded-xl p-4">
      <div className="text-xs tracking-wide text-zinc-400 uppercase">{label}</div>
      <div className="mt-2 font-mono text-2xl text-zinc-50">{value}</div>
      {detail ? <div className="mt-1 text-xs text-zinc-400">{detail}</div> : null}
    </div>
  );
}
