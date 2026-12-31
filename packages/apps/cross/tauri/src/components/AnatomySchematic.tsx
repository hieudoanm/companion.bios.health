export function AnatomySchematic() {
  return (
    <svg
      role="img"
      aria-label="Educational porcine vagus-heart pathway schematic"
      viewBox="0 0 920 520"
      className="w-full rounded-lg bg-zinc-950/70"
    >
      <defs>
        <marker id="arrow-white" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
          <path d="M0,0 L8,4 L0,8 Z" fill="#f4f4f5" />
        </marker>
        <marker id="arrow-gray" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
          <path d="M0,0 L8,4 L0,8 Z" fill="#a1a1aa" />
        </marker>
        <linearGradient id="nerve" x1="0" x2="1">
          <stop offset="0" stopColor="#f4f4f5" />
          <stop offset="1" stopColor="#71717a" />
        </linearGradient>
      </defs>
      <rect width="920" height="520" fill="#000000" />
      <text
        x="42"
        y="54"
        fill="#f4f4f5"
        fontSize="13"
        fontFamily="ui-monospace, monospace"
        letterSpacing="2"
      >
        EDUCATIONAL SCHEMATIC · PORCINE VAGUS–HEART PATHWAY
      </text>

      <ellipse cx="220" cy="105" rx="88" ry="56" fill="#18181b" stroke="#f4f4f5" strokeWidth="2" />
      <text x="220" y="100" fill="#f4f4f5" fontSize="18" textAnchor="middle">
        brainstem
      </text>
      <text x="220" y="124" fill="#a1a1aa" fontSize="12" textAnchor="middle">
        central autonomic pathways
      </text>

      <path
        d="M235 158 C250 210 246 255 232 310 C224 344 228 380 248 410"
        fill="none"
        stroke="url(#nerve)"
        strokeWidth="16"
        strokeLinecap="round"
        opacity="0.9"
      />
      <text x="34" y="225" fill="#e4e4e7" fontSize="16">
        cervical vagus
      </text>
      <text x="34" y="248" fill="#a1a1aa" fontSize="12">
        mixed fibers
      </text>

      <g transform="translate(198 238) rotate(78)">
        <rect
          x="-20"
          y="-36"
          width="40"
          height="72"
          rx="15"
          fill="#000000"
          stroke="var(--color-info)"
          strokeWidth="3"
        />
        <line x1="-16" y1="-18" x2="16" y2="-18" stroke="var(--color-info)" strokeWidth="2" />
        <line x1="-16" y1="18" x2="16" y2="18" stroke="var(--color-info)" strokeWidth="2" />
      </g>
      <text x="275" y="252" fill="var(--color-info)" fontSize="14">
        stimulation cuff
      </text>
      <text x="275" y="272" fill="#a1a1aa" fontSize="11">
        current × frequency × pulse width
      </text>

      <g transform="translate(205 330) rotate(96)">
        <rect
          x="-20"
          y="-36"
          width="40"
          height="72"
          rx="15"
          fill="#000000"
          stroke="#f4f4f5"
          strokeWidth="3"
        />
        <line x1="-16" y1="-18" x2="16" y2="-18" stroke="#f4f4f5" strokeWidth="2" />
        <line x1="-16" y1="18" x2="16" y2="18" stroke="#f4f4f5" strokeWidth="2" />
      </g>
      <text x="275" y="342" fill="#f4f4f5" fontSize="14">
        rostral recording cuff
      </text>
      <text x="275" y="362" fill="#a1a1aa" fontSize="11">
        evoked compound action potentials
      </text>

      <path
        d="M252 408 C330 442 410 452 500 432"
        fill="none"
        stroke="#f4f4f5"
        strokeWidth="5"
        markerEnd="url(#arrow-white)"
      />
      <path
        d="M500 458 C405 480 328 468 254 432"
        fill="none"
        stroke="#a1a1aa"
        strokeWidth="5"
        strokeDasharray="9 6"
        markerEnd="url(#arrow-gray)"
        opacity="0.9"
      />
      <text x="337" y="432" fill="#f4f4f5" fontSize="11">
        efferent direction · solid
      </text>
      <text x="345" y="475" fill="#a1a1aa" fontSize="11">
        afferent direction · dashed
      </text>

      <g transform="translate(635 320)">
        <path
          d="M0 -80 C-78 -112 -138 -48 -116 38 C-96 116 -8 156 0 166 C8 156 96 116 116 38 C138 -48 78 -112 0 -80Z"
          fill="#18181b"
          stroke="#f4f4f5"
          strokeWidth="4"
        />
        <path d="M0 -80 L0 164" stroke="#71717a" strokeWidth="2" opacity="0.6" />
        <text x="0" y="28" fill="#f4f4f5" fontSize="20" textAnchor="middle">
          heart
        </text>
        <text x="0" y="54" fill="#a1a1aa" fontSize="12" textAnchor="middle">
          ECG / rate response
        </text>
      </g>
      <path
        d="M502 431 C540 410 558 380 580 350"
        fill="none"
        stroke="#f4f4f5"
        strokeWidth="4"
        strokeDasharray="8 6"
        markerEnd="url(#arrow-white)"
      />
      <text x="497" y="382" fill="#f4f4f5" fontSize="12">
        cardiac branches
      </text>

      <rect
        x="42"
        y="420"
        width="258"
        height="66"
        rx="10"
        fill="#000000"
        stroke="var(--color-warning)"
      />
      <text x="58" y="445" fill="var(--color-warning)" fontSize="12">
        stimulation artifact ≠ neural recruitment
      </text>
      <text x="58" y="468" fill="#a1a1aa" fontSize="11">
        inspect timing, waveform, and quality flags
      </text>

      <rect x="748" y="102" width="132" height="92" rx="10" fill="#000000" stroke="#3f3f46" />
      <text x="762" y="130" fill="#e4e4e7" fontSize="12">
        interpretation
      </text>
      <text x="762" y="153" fill="#a1a1aa" fontSize="10">
        cardiac response is an
      </text>
      <text x="762" y="170" fill="#a1a1aa" fontSize="10">
        indirect physiological
      </text>
      <text x="762" y="187" fill="#a1a1aa" fontSize="10">
        biomarker
      </text>
    </svg>
  );
}
