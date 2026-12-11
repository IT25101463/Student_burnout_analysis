import { useEffect, useId, useState } from 'react'
import { clampToField, isAnswered } from '../model'

function ChoiceField({ field, value, onChange, missing }) {
  const labelId = useId()
  return (
    <fieldset className={`field ${missing ? 'is-missing' : ''}`} data-field={field.key}>
      <legend id={labelId} className="field-label">{field.label}</legend>
      <div className={`choice-group ${field.options.length > 6 ? 'is-dense' : ''}`} role="radiogroup" aria-labelledby={labelId}>
        {field.options.map((option) => {
          const selected = value === option
          return (
            <button
              type="button"
              key={option}
              role="radio"
              aria-checked={selected}
              className={`choice ${selected ? 'is-selected' : ''}`}
              onClick={() => onChange(field.key, option)}
            >
              {field.optionLabel ? field.optionLabel(option) : option}
            </button>
          )
        })}
      </div>
      {missing && <p className="field-missing">Choose one to continue.</p>}
    </fieldset>
  )
}

function AgeField({ field, value, onChange, missing }) {
  const ages = []
  for (let age = field.min; age <= field.max; age += field.step) ages.push(age)
  return <ChoiceField field={{ ...field, options: ages }} value={value} onChange={onChange} missing={missing} />
}

function SliderField({ field, value, onChange, missing }) {
  const id = useId()
  const answered = isAnswered(value)
  const middle = clampToField(field, (field.min + field.max) / 2)
  const shown = answered ? value : middle
  const percent = ((shown - field.min) / (field.max - field.min)) * 100

  const [draft, setDraft] = useState(answered ? String(value) : '')
  const [note, setNote] = useState('')

  useEffect(() => {
    setDraft(answered ? String(value) : '')
  }, [value, answered])

  const commitSlider = (raw) => {
    setNote('')
    onChange(field.key, clampToField(field, raw))
  }

  const commitDraft = () => {
    if (draft.trim() === '') {
      setDraft(answered ? String(value) : '')
      return
    }
    const next = clampToField(field, draft)
    if (next === null) {
      setNote(`Enter a number from ${field.min} to ${field.max}.`)
      setDraft(answered ? String(value) : '')
      return
    }
    const typed = Number(draft)
    if (typed > field.max) setNote(`Set to ${field.max}, the highest allowed.`)
    else if (typed < field.min) setNote(`Set to ${field.min}, the lowest allowed.`)
    else if (typed !== next) setNote(`Rounded to ${next}.`)
    else setNote('')
    onChange(field.key, next)
  }

  return (
    <div className={`field slider-field ${answered ? 'is-answered' : 'is-unset'} ${missing ? 'is-missing' : ''}`} data-field={field.key}>
      <div className="slider-head">
        <label className="field-label" htmlFor={id}>{field.label}</label>
        <div className="value-box">
          <input
            type="text"
            inputMode="decimal"
            aria-label={`${field.label} value`}
            placeholder="–"
            value={draft}
            onChange={(event) => setDraft(event.target.value)}
            onBlur={commitDraft}
            onKeyDown={(event) => { if (event.key === 'Enter') { event.preventDefault(); commitDraft() } }}
          />
          {field.unit && <span>{field.unit}</span>}
        </div>
      </div>

      <div className="slider-track" style={{ '--fill': `${percent}%` }}>
        <input
          id={id}
          type="range"
          min={field.min}
          max={field.max}
          step={field.sliderStep || field.step}
          value={shown}
          aria-valuetext={answered ? `${value}${field.unit ? ` ${field.unit}` : ''}` : 'Not answered'}
          onChange={(event) => commitSlider(event.target.value)}
          onPointerUp={(event) => { if (!answered) commitSlider(event.currentTarget.value) }}
          onKeyUp={(event) => { if (!answered && event.key !== 'Tab') commitSlider(event.currentTarget.value) }}
        />
      </div>

      <div className="slider-anchors" aria-hidden="true">
        <span>{field.anchors[0]}</span>
        <span>{field.anchors[1]}</span>
      </div>

      {field.hint && <p className="field-hint">{field.hint}</p>}
      {note && <p className="field-note" role="status">{note}</p>}
      {missing && !answered && <p className="field-missing">Move the slider or type a value to answer.</p>}
    </div>
  )
}

export default function Field(props) {
  if (props.field.kind === 'choice') return <ChoiceField {...props} />
  if (props.field.kind === 'stepper') return <AgeField {...props} />
  return <SliderField {...props} />
}
