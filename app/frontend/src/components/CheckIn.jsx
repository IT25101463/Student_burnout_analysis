import { useEffect, useRef, useState } from 'react'
import { ArrowLeft, Check, LoaderCircle, Pencil, RotateCcw } from 'lucide-react'
import EnergyRing from './EnergyRing'
import Field from './Fields'
import Result from './Result'
import { predict } from '../api'
import {
  TOTAL_QUESTIONS, countAnswered, emptyAnswers, formatValue, isAnswered, steps,
} from '../model'

const REVIEW = steps.length

export default function CheckIn({ onServerState }) {
  const [answers, setAnswers] = useState(emptyAnswers)
  const [stepIndex, setStepIndex] = useState(0)
  const [direction, setDirection] = useState('forward')
  const [missing, setMissing] = useState([])
  const [status, setStatus] = useState('idle') // idle | sending | waking | done | error
  const [error, setError] = useState('')
  const [result, setResult] = useState(null)
  const panelRef = useRef(null)
  const layoutRef = useRef(null)
  const headingRef = useRef(null)
  const firstRender = useRef(true)

  const answered = countAnswered(answers)
  const step = steps[stepIndex]
  const busy = status === 'sending' || status === 'waking'

  // Move focus to the new step's heading so keyboard and screen-reader users follow along.
  useEffect(() => {
    if (firstRender.current) { firstRender.current = false; return }
    headingRef.current?.focus({ preventScroll: true })
    if (result) {
      // Bring the score ring into view: on phones it sits above the panel.
      layoutRef.current?.scrollIntoView({ block: 'start' })
      return
    }
    const top = panelRef.current?.getBoundingClientRect().top ?? 0
    if (top < 80) panelRef.current?.scrollIntoView({ block: 'start' })
  }, [stepIndex, result])

  const goTo = (index) => {
    setDirection(index > stepIndex ? 'forward' : 'back')
    setMissing([])
    setStepIndex(index)
  }

  const setAnswer = (key, value) => {
    setAnswers((current) => ({ ...current, [key]: value }))
    setMissing((current) => current.filter((item) => item !== key))
  }

  const next = () => {
    const unanswered = step.fields.filter((field) => !isAnswered(answers[field.key])).map((field) => field.key)
    if (unanswered.length) {
      setMissing(unanswered)
      requestAnimationFrame(() => {
        panelRef.current?.querySelector(`[data-field="${unanswered[0]}"] input, [data-field="${unanswered[0]}"] button`)?.focus()
      })
      return
    }
    goTo(stepIndex + 1)
  }

  const submit = async () => {
    setStatus('sending')
    setError('')
    try {
      const prediction = await predict(answers, () => { setStatus('waking'); onServerState('waking') })
      setResult(prediction)
      setStatus('done')
      onServerState('ready')
    } catch (predictionError) {
      setError(predictionError.message)
      setStatus('error')
      onServerState('offline')
    }
  }

  const startOver = () => {
    setAnswers(emptyAnswers)
    setResult(null)
    setStatus('idle')
    setDirection('back')
    setStepIndex(0)
  }

  const editAnswers = () => {
    setResult(null)
    setStatus('idle')
    setDirection('back')
    setStepIndex(REVIEW)
  }

  const remaining = step ? step.fields.filter((field) => !isAnswered(answers[field.key])).length : 0

  let ring
  if (result) {
    ring = (
      <EnergyRing mode="result" score={Number(result.burnout_score)} risk={result.risk_level}
        label={`Burnout score ${result.burnout_score} out of 10, ${result.risk_level} risk`}>
        <ScoreReadout score={Number(result.burnout_score)} />
      </EnergyRing>
    )
  } else {
    ring = (
      <EnergyRing mode="progress" answered={answered} busy={busy}
        label={`${answered} of ${TOTAL_QUESTIONS} questions answered`}>
        <span className="ring-count"><strong>{answered}</strong><small>of {TOTAL_QUESTIONS}</small></span>
        <span className="ring-caption">{busy ? 'Reading your answers' : 'questions answered'}</span>
      </EnergyRing>
    )
  }

  return (
    <div className="checkin-layout" ref={layoutRef}>
      <div className="checkin-ring">
        {ring}
        {!result && (
          <ol className="step-rail" aria-label="Check-in steps">
            {steps.map((item, index) => {
              const done = item.fields.every((field) => isAnswered(answers[field.key]))
              const state = index === stepIndex ? 'current' : done ? 'done' : 'todo'
              return (
                <li key={item.id} className={`rail-${state}`} aria-current={state === 'current' ? 'step' : undefined}>
                  <span className="rail-dot">{done && state !== 'current' ? <Check size={12} strokeWidth={3} /> : index + 1}</span>
                  {item.title}
                </li>
              )
            })}
            <li className={stepIndex === REVIEW ? 'rail-current' : 'rail-todo'}>
              <span className="rail-dot">{steps.length + 1}</span>Review
            </li>
          </ol>
        )}
      </div>

      <div className="glass-panel checkin-panel" ref={panelRef}>
        {result ? (
          <Result result={result} answers={answers} headingRef={headingRef} onStartOver={startOver} onEdit={editAnswers} />
        ) : stepIndex < REVIEW ? (
          <div className={`step-view slide-${direction}`} key={step.id}>
            <MiniProgress answered={answered} />
            <p className="step-count">Step {stepIndex + 1} of {steps.length + 1}</p>
            <h3 className="step-title" tabIndex={-1} ref={headingRef}>{step.title}</h3>
            <p className="step-intro">{step.intro}</p>

            <div className="step-fields">
              {step.fields.map((field) => (
                <Field key={field.key} field={field} value={answers[field.key]} onChange={setAnswer} missing={missing.includes(field.key)} />
              ))}
            </div>

            <div className="step-actions">
              {stepIndex > 0 ? (
                <button type="button" className="button-ghost" onClick={() => goTo(stepIndex - 1)}>
                  <ArrowLeft size={17} /> Back
                </button>
              ) : <span />}
              <div className="continue-wrap">
                {missing.length > 0 && (
                  <p className="continue-hint" role="alert">
                    Answer {missing.length === 1 ? 'the highlighted question' : `the ${missing.length} highlighted questions`} to continue.
                  </p>
                )}
                <button type="button" className={`button-primary ${remaining ? 'is-waiting' : ''}`} onClick={next}>
                  {stepIndex === REVIEW - 1 ? 'Review answers' : 'Continue'}
                </button>
              </div>
            </div>
          </div>
        ) : (
          <div className={`step-view slide-${direction}`} key="review">
            <MiniProgress answered={answered} />
            <p className="step-count">Step {steps.length + 1} of {steps.length + 1}</p>
            <h3 className="step-title" tabIndex={-1} ref={headingRef}>Check your answers</h3>
            <p className="step-intro">Nothing is saved or stored. Your answers are only used to make this one estimate.</p>

            <div className="review-list">
              {steps.map((item, index) => (
                <section className="review-group" key={item.id}>
                  <div className="review-head">
                    <h4>{item.title}</h4>
                    <button type="button" className="button-link" onClick={() => goTo(index)} disabled={busy}>
                      <Pencil size={14} /> Edit
                    </button>
                  </div>
                  <dl>
                    {item.fields.map((field) => (
                      <div key={field.key}>
                        <dt>{field.label}</dt>
                        <dd>{formatValue(field, answers[field.key])}</dd>
                      </div>
                    ))}
                  </dl>
                </section>
              ))}
            </div>

            {status === 'error' && (
              <div className="notice notice-error" role="alert">
                <strong>We could not get your result.</strong> {error}
              </div>
            )}
            {status === 'waking' && (
              <div className="notice" role="status">
                The model server was asleep and is starting up. This can take up to a minute, and only happens to the first visitor in a while.
              </div>
            )}

            <div className="step-actions">
              <button type="button" className="button-ghost" onClick={() => goTo(REVIEW - 1)} disabled={busy}>
                <ArrowLeft size={17} /> Back
              </button>
              <button type="button" className="button-primary" onClick={submit} disabled={busy || answered < TOTAL_QUESTIONS}>
                {busy ? <><LoaderCircle className="spin" size={18} /> {status === 'waking' ? 'Waking the server' : 'Getting your result'}</>
                  : status === 'error' ? <><RotateCcw size={17} /> Try again</> : 'See my result'}
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

// Phone-sized progress strip: the ring scrolls out of view on small screens.
function MiniProgress({ answered }) {
  return (
    <div className="mini-progress" aria-hidden="true">
      {Array.from({ length: TOTAL_QUESTIONS }, (_, index) => <i key={index} className={index < answered ? 'lit' : ''} />)}
    </div>
  )
}

function ScoreReadout({ score }) {
  const [shown, setShown] = useState(0)
  useEffect(() => {
    const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches
    if (reduce) { setShown(score); return undefined }
    let frame
    const started = performance.now()
    const tick = (now) => {
      const t = Math.min(1, (now - started) / 1400)
      const eased = 1 - Math.pow(1 - t, 3)
      setShown(score * eased)
      if (t < 1) frame = requestAnimationFrame(tick)
    }
    frame = requestAnimationFrame(tick)
    return () => cancelAnimationFrame(frame)
  }, [score])
  return (
    <>
      <span className="ring-score-value">{shown.toFixed(1)}</span>
      <span className="ring-caption">burnout score out of 10</span>
    </>
  )
}
