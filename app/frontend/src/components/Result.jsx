import { Phone, RotateCcw, SlidersHorizontal } from 'lucide-react'
import { pressureSignals, riskCopy } from '../model'

const ORDER = ['Low', 'Medium', 'High']

export default function Result({ result, answers, headingRef, onStartOver, onEdit }) {
  const risk = result.risk_level
  const copy = riskCopy[risk] || riskCopy.Medium
  const signals = pressureSignals(answers)
  const probabilities = result.probabilities || {}
  const concerned = risk !== 'Low'

  return (
    <div className={`result-view risk-${risk.toLowerCase()}`}>
      <p className="risk-badge"><span className="risk-dot" />{risk} risk</p>
      <h3 className="step-title" tabIndex={-1} ref={headingRef}>{copy.headline}</h3>
      <p className="result-body">{copy.body}</p>

      <section className="result-block">
        <h4>How sure the model is</h4>
        <div className="probability-bars">
          {ORDER.filter((label) => label in probabilities).map((label, index) => {
            const value = probabilities[label]
            return (
              <div className={`probability probability-${label.toLowerCase()}`} key={label}>
                <span>{label}</span>
                <div className="probability-track">
                  <i style={{ '--w': `${Math.max(1.5, value * 100)}%`, '--delay': `${0.5 + index * 0.12}s` }} />
                </div>
                <strong>{Math.round(value * 100)}%</strong>
              </div>
            )
          })}
        </div>
      </section>

      {signals.length > 0 && (
        <section className="result-block">
          <h4>What weighed most in your answers</h4>
          <ul className="signal-list">
            {signals.map((signal) => (
              <li key={signal.label}><strong>{signal.label}</strong><span>{signal.detail}</span></li>
            ))}
          </ul>
        </section>
      )}

      <section className={`support-box ${concerned ? 'is-emphasised' : ''}`}>
        <h4>{concerned ? 'Talk to someone this week' : 'If things change'}</h4>
        <p>Free, confidential phone support in Sri Lanka, 24 hours a day:</p>
        <div className="support-lines">
          <a href="tel:1333"><Phone size={15} /> 1333 <span>CCCline crisis support</span></a>
          <a href="tel:1926"><Phone size={15} /> 1926 <span>National Mental Health Helpline</span></a>
        </div>
        <p className="support-extra">Your university's student counselling service is another good place to start.</p>
      </section>

      <div className="step-actions">
        <button type="button" className="button-ghost" onClick={onEdit}><SlidersHorizontal size={16} /> Change answers</button>
        <button type="button" className="button-primary" onClick={onStartOver}><RotateCcw size={16} /> Start a new check-in</button>
      </div>
    </div>
  )
}
