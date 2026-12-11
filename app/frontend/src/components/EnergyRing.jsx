import { TOTAL_QUESTIONS } from '../model'

const SIZE = 320
const CENTER = SIZE / 2
const RADIUS = 136
const GAP_DEGREES = 5
const SEGMENT_DEGREES = 360 / TOTAL_QUESTIONS

const polar = (degrees, radius = RADIUS) => {
  const radians = ((degrees - 90) * Math.PI) / 180
  return [CENTER + radius * Math.cos(radians), CENTER + radius * Math.sin(radians)]
}

const arcPath = (startDegrees, endDegrees) => {
  const [x1, y1] = polar(startDegrees)
  const [x2, y2] = polar(endDegrees)
  const largeArc = endDegrees - startDegrees > 180 ? 1 : 0
  return `M ${x1} ${y1} A ${RADIUS} ${RADIUS} 0 ${largeArc} 1 ${x2} ${y2}`
}

const SEGMENTS = Array.from({ length: TOTAL_QUESTIONS }, (_, index) => {
  const start = index * SEGMENT_DEGREES + GAP_DEGREES / 2
  return arcPath(start, start + SEGMENT_DEGREES - GAP_DEGREES)
})

const CIRCUMFERENCE = 2 * Math.PI * RADIUS

/**
 * The page's signature element: 15 segments, one per question.
 *  - mode "intro":    segments light up once on load, then the ring breathes
 *  - mode "progress": lit segments = answered questions
 *  - mode "result":   a continuous arc shows the burnout score out of 10
 */
export default function EnergyRing({ mode = 'intro', answered = 0, score = 0, risk = 'Low', busy = false, children, label }) {
  const fraction = Math.min(1, Math.max(0, score / 10))

  return (
    <div className={`energy-ring mode-${mode} ${busy ? 'is-busy' : ''} risk-${risk.toLowerCase()}`} role="img" aria-label={label}>
      <svg viewBox={`0 0 ${SIZE} ${SIZE}`} aria-hidden="true">
        <defs>
          <linearGradient id="ring-lit" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stopColor="#c4ccff" />
            <stop offset="100%" stopColor="#7d8cff" />
          </linearGradient>
          <filter id="ring-glow" x="-30%" y="-30%" width="160%" height="160%">
            <feGaussianBlur stdDeviation="6" result="blur" />
            <feMerge>
              <feMergeNode in="blur" />
              <feMergeNode in="SourceGraphic" />
            </feMerge>
          </filter>
        </defs>

        <circle className="ring-halo" cx={CENTER} cy={CENTER} r={RADIUS - 26} />

        <g className="ring-segments">
          {SEGMENTS.map((d, index) => (
            <path
              key={d}
              d={d}
              className={mode === 'progress' && index < answered ? 'segment lit' : 'segment'}
              style={{ '--i': index }}
            />
          ))}
        </g>

        {mode === 'result' && (
          <circle
            className="ring-score"
            cx={CENTER}
            cy={CENTER}
            r={RADIUS}
            filter="url(#ring-glow)"
            style={{
              strokeDasharray: CIRCUMFERENCE,
              '--target-offset': CIRCUMFERENCE * (1 - fraction),
              '--full-offset': CIRCUMFERENCE,
            }}
            transform={`rotate(-90 ${CENTER} ${CENTER})`}
          />
        )}
      </svg>
      <div className="ring-center">{children}</div>
    </div>
  )
}
