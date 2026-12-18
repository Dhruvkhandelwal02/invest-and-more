import { useState } from "react";

export default function PriceChart({
  history = [],
  idealLow,
  idealHigh,
  low52w,
}) {
  const [hoverIdx, setHoverIdx] = useState(null);

  if (!history.length) {
    return (
      <div className="muted" style={{ padding: "32px 0", textAlign: "center" }}>
        No historical price points available.
      </div>
    );
  }

  const width = 820;
  const height = 280;
  const padL = 62;
  const padR = 18;
  const padT = 18;
  const padB = 28;
  const plotW = width - padL - padR;
  const plotH = height - padT - padB;

  const closes = history.map((p) => p.close);
  const allValues = [...closes];
  if (idealLow) allValues.push(idealLow);
  if (idealHigh) allValues.push(idealHigh);
  if (low52w) allValues.push(low52w);

  const minVal = Math.min(...allValues) * 0.97;
  const maxVal = Math.max(...allValues) * 1.03;
  const range = maxVal - minVal || 1;

  const xFor = (i) =>
    padL + (history.length === 1 ? plotW / 2 : (i / (history.length - 1)) * plotW);
  const yFor = (val) => padT + ((maxVal - val) / range) * plotH;

  const linePoints = history
    .map((p, i) => `${xFor(i).toFixed(1)},${yFor(p.close).toFixed(1)}`)
    .join(" ");

  const areaPath = `M ${xFor(0).toFixed(1)},${(padT + plotH).toFixed(1)} L ${linePoints.replace(
    / /g,
    " L "
  )} L ${xFor(history.length - 1).toFixed(1)},${(padT + plotH).toFixed(1)} Z`;

  const zoneTopY = yFor(idealHigh);
  const zoneBottomY = yFor(idealLow);
  const zoneH = Math.max(2, zoneBottomY - zoneTopY);

  const yTicks = [0, 0.25, 0.5, 0.75, 1].map((t) => maxVal - t * range);
  const activePoint = hoverIdx !== null ? history[hoverIdx] : history[history.length - 1];

  const handlePointer = (clientX, target) => {
    const rect = target.getBoundingClientRect();
    const relX = ((clientX - rect.left) / rect.width) * width;
    const clamped = Math.max(padL, Math.min(width - padR, relX));
    const idx = Math.round(((clamped - padL) / plotW) * (history.length - 1));
    setHoverIdx(Math.max(0, Math.min(history.length - 1, idx)));
  };

  return (
    <div>
      <div
        style={{
          display: "flex",
          flexWrap: "wrap",
          justifyContent: "space-between",
          gap: 10,
          marginBottom: 10,
          fontSize: "0.84rem",
        }}
      >
        <div>
          <strong>{activePoint.date}</strong> &nbsp;|&nbsp; Close:{" "}
          <span className="text-green">₹{activePoint.close.toLocaleString("en-IN")}</span>
          {" · "}H: ₹{activePoint.high.toLocaleString("en-IN")}
          {" · "}L: ₹{activePoint.low.toLocaleString("en-IN")}
        </div>
        <div className="muted" style={{ display: "flex", flexWrap: "wrap", gap: 12 }}>
          <span>
            <span style={{ color: "var(--accent)" }}>■</span> Ideal Buy Zone (₹{idealLow}–₹{idealHigh})
          </span>
          <span>
            <span style={{ color: "var(--amber)" }}>---</span> 52W Low (₹{low52w})
          </span>
        </div>
      </div>

      <svg
        viewBox={`0 0 ${width} ${height}`}
        style={{ width: "100%", height: "auto", display: "block", touchAction: "pan-y" }}
        onMouseMove={(e) => handlePointer(e.clientX, e.currentTarget)}
        onTouchMove={(e) => {
          if (e.touches[0]) handlePointer(e.touches[0].clientX, e.currentTarget);
        }}
        onMouseLeave={() => setHoverIdx(null)}
      >
        <defs>
          <linearGradient id="priceAreaGrad" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#2563eb" stopOpacity="0.22" />
            <stop offset="100%" stopColor="#2563eb" stopOpacity="0.01" />
          </linearGradient>
        </defs>

        {yTicks.map((val, idx) => {
          const y = yFor(val);
          return (
            <g key={idx}>
              <line
                x1={padL}
                y1={y}
                x2={width - padR}
                y2={y}
                stroke="var(--border)"
                strokeWidth="1"
              />
              <text
                x={padL - 8}
                y={y + 4}
                textAnchor="end"
                fill="var(--muted)"
                fontSize="11"
              >
                ₹{Math.round(val).toLocaleString("en-IN")}
              </text>
            </g>
          );
        })}

        <rect
          x={padL}
          y={zoneTopY}
          width={plotW}
          height={zoneH}
          fill="rgba(16, 185, 129, 0.14)"
          stroke="rgba(16, 185, 129, 0.45)"
          strokeDasharray="4 4"
        />

        {low52w ? (
          <line
            x1={padL}
            y1={yFor(low52w)}
            x2={width - padR}
            y2={yFor(low52w)}
            stroke="#d97706"
            strokeWidth="1.3"
            strokeDasharray="5 5"
          />
        ) : null}

        <path d={areaPath} fill="url(#priceAreaGrad)" />
        <polyline
          fill="none"
          stroke="var(--blue)"
          strokeWidth="2.2"
          points={linePoints}
        />

        {hoverIdx !== null ? (
          <g>
            <line
              x1={xFor(hoverIdx)}
              y1={padT}
              x2={xFor(hoverIdx)}
              y2={padT + plotH}
              stroke="var(--muted)"
              strokeDasharray="3 3"
            />
            <circle
              cx={xFor(hoverIdx)}
              cy={yFor(history[hoverIdx].close)}
              r="5"
              fill="var(--accent)"
              stroke="var(--surface)"
              strokeWidth="2"
            />
          </g>
        ) : null}

        <text x={padL} y={height - 6} fill="var(--muted)" fontSize="11">
          {history[0].date}
        </text>
        <text
          x={width - padR}
          y={height - 6}
          textAnchor="end"
          fill="var(--muted)"
          fontSize="11"
        >
          {history[history.length - 1].date}
        </text>
      </svg>
    </div>
  );
}
