import { useEffect, useMemo, useState } from 'react'
import {
  Activity, AlertCircle, BrainCircuit, CheckCircle2, Gauge,
  HeartPulse, LoaderCircle, RefreshCw, ShieldCheck,
} from 'lucide-react'
import { defaults, groups, insightsFor } from './model'
import { checkHealth, predict } from './api'

function InputField({ field, value, onChange }) {
  const id = `field-${field.key}`

  if (field.type === 'select') {
    return (
      <label className="input-field" htmlFor={id}>
        <span>{field.label}</span>
        <select id={id} value={value} onChange={(event) => onChange(field.key, field.key === 'academic_year' ? Number(event.target.value) : event.target.value)}>
          {field.options.map((option) => (
            <option key={option} value={option}>{field.optionLabel ? field.optionLabel(option) : option}</option>
          ))}
        </select>
      </label>
    )
  }

  return (
    <label className="input-field" htmlFor={id}>
      <span>{field.label}</span>
      <div className="number-input">
        <input
          id={id}
          type="number"
          min={field.min}
          max={field.max}
          step={field.step}
          value={value}
          onChange={(event) => onChange(field.key, Number(event.target.value))}
        />
        {field.unit && <small>{field.unit}</small>}
      </div>
      <small className="range-hint">Allowed range: {field.min}–{field.max}</small>
    </label>
  )
}

function ResultPanel({ result, form, onReset }) {
  if (!result) {
    return (
      <aside className="result-panel empty-result">
        <div className="empty-icon"><Gauge size={30} /></div>
        <h2>Your result will appear here</h2>
        <p>Complete the form and select <strong>Predict burnout risk</strong>.</p>
        <div className="model-note">
          <BrainCircuit size={18} />
          <span>Uses the saved Logistic Regression and Gradient Boosting pipelines.</span>
        </div>
      </aside>
    )
  }

  const score = Number(result.burnout_score)
  const factors = insightsFor(form)
  const riskClass = String(result.risk_level).toLowerCase()

  return (
    <aside className="result-panel result-ready">
      <div className="result-title">
        <div>
          <span>Prediction result</span>
          <h2>Burnout risk</h2>
        </div>
        <div className={`risk-chip ${riskClass}`}>{result.risk_level}</div>
      </div>

      <div className="score-block">
        <strong>{score.toFixed(2)}</strong>
        <span>Predicted score out of 10</span>
        <div className="score-track"><i style={{ width: `${Math.min(100, Math.max(0, score * 10))}%` }} /></div>
      </div>

      <div className="probability-list">
        <h3>Risk probabilities</h3>
        {Object.entries(result.probabilities || {}).map(([label, probability]) => (
          <div className="probability-row" key={label}>
            <span>{label}</span>
            <div><i style={{ width: `${probability * 100}%` }} /></div>
            <strong>{Math.round(probability * 100)}%</strong>
          </div>
        ))}
      </div>

      <div className="factor-list-simple">
        <h3>Highest reported pressure signals</h3>
        {factors.map((factor) => (
          <div key={factor.label}>
            <AlertCircle size={15} />
            <span><strong>{factor.label}</strong><small>{factor.detail}</small></span>
          </div>
        ))}
      </div>

      <div className="verified-model">
        <CheckCircle2 size={17} />
        <span>Input rounding, encoding and scaling were applied by the trained pipelines</span>
      </div>

      <button className="secondary-button" onClick={onReset}><RefreshCw size={16} /> Clear result</button>
    </aside>
  )
}

export default function App() {
  const [form, setForm] = useState(defaults)
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [backendOnline, setBackendOnline] = useState(null)

  const fieldsByGroup = useMemo(() => groups.map((group) => ({ ...group, fields: group.fields })), [])

  useEffect(() => {
    checkHealth().then(() => setBackendOnline(true)).catch(() => setBackendOnline(false))
  }, [])

  const updateField = (key, value) => {
    setForm((current) => ({ ...current, [key]: value }))
    setResult(null)
    setError('')
  }

  const submit = async (event) => {
    event.preventDefault()
    setLoading(true)
    setError('')
    setResult(null)
    try {
      const prediction = await predict(form)
      setResult(prediction)
      setBackendOnline(true)
    } catch (predictionError) {
      setError(predictionError.message)
      setBackendOnline(false)
    } finally {
      setLoading(false)
    }
  }

  const reset = () => {
    setForm(defaults)
    setResult(null)
    setError('')
  }

  return (
    <div className="app-shell">
      <header className="simple-header">
        <div className="brand-simple">
          <span><BrainCircuit size={22} /></span>
          <div><strong>Student Burnout Predictor</strong><small>Machine learning project</small></div>
        </div>
        <div className={`api-status ${backendOnline === true ? 'online' : backendOnline === false ? 'offline' : ''}`}>
          <i /> {backendOnline === true ? 'Backend connected' : backendOnline === false ? 'Backend offline' : 'Checking backend'}
        </div>
      </header>

      <main className="simple-main">
        <section className="page-intro">
          <div>
            <span className="page-label"><Activity size={15} /> Burnout assessment</span>
            <h1>Predict student burnout risk</h1>
            <p>Enter the student’s current academic, wellbeing and lifestyle information.</p>
          </div>
          <div className="privacy-badge"><ShieldCheck size={18} /><span><strong>15 model inputs</strong><small>No target leakage</small></span></div>
        </section>

        <div className="workspace-grid">
          <form className="prediction-form" onSubmit={submit}>
            {fieldsByGroup.map((group) => (
              <section className="form-section" key={group.id}>
                <div className="form-section-heading">
                  <span>{group.kicker.split(' / ')[0]}</span>
                  <div><h2>{group.title}</h2><p>{group.description}</p></div>
                </div>
                <div className={`simple-fields ${group.fields.length > 4 ? 'three-columns' : ''}`}>
                  {group.fields.map((field) => (
                    <InputField key={field.key} field={field} value={form[field.key]} onChange={updateField} />
                  ))}
                </div>
              </section>
            ))}

            {error && <div className="form-error"><AlertCircle size={18} /><span><strong>Prediction unavailable</strong>{error}</span></div>}

            <div className="submit-row">
              <button type="button" className="secondary-button" onClick={reset}>Reset form</button>
              <button type="submit" className="predict-button" disabled={loading}>
                {loading ? <><LoaderCircle className="spin" size={18} /> Predicting…</> : <><HeartPulse size={18} /> Predict burnout risk</>}
              </button>
            </div>
          </form>

          <ResultPanel result={result} form={form} onReset={() => setResult(null)} />
        </div>

        <p className="medical-note">This educational prediction is not a medical diagnosis. Seek qualified support if a student is distressed or unsafe.</p>
      </main>
    </div>
  )
}
