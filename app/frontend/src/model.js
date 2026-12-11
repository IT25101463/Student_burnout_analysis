// The 15 model inputs, grouped into short steps. Ranges match the API's validation exactly,
// so nothing the form lets a person choose can be rejected by the server.

export const steps = [
  {
    id: 'about',
    title: 'About you',
    intro: 'A little context so your answers are compared with students like you.',
    fields: [
      { key: 'age', label: 'Age', kind: 'stepper', min: 17, max: 29, step: 1, unit: 'years' },
      { key: 'gender', label: 'Gender', kind: 'choice', options: ['Female', 'Male', 'Other'] },
      {
        key: 'academic_year', label: 'Academic year', kind: 'choice',
        options: [1, 2, 3, 4], optionLabel: (v) => `Year ${v}`,
      },
    ],
  },
  {
    id: 'study',
    title: 'Your studies',
    intro: 'Think about a typical day over the past two weeks.',
    fields: [
      {
        key: 'study_hours_per_day', label: 'How many hours do you study a day?', kind: 'slider',
        min: 0, max: 11.5, step: 0.5, unit: 'h', anchors: ['None', '11.5 hours'],
      },
      {
        key: 'exam_pressure', label: 'How much pressure do exams put on you?', kind: 'slider',
        min: 1, max: 10, step: 1, anchors: ['Barely any', 'Overwhelming'],
      },
      {
        key: 'academic_performance', label: 'What is your current average mark?', kind: 'slider',
        min: 50, max: 90, step: 0.1, sliderStep: 1, unit: '/ 100', anchors: ['50', '90'],
        hint: 'Use your latest overall average or GPA converted to marks.',
      },
    ],
  },
  {
    id: 'feelings',
    title: 'How you feel',
    intro: 'There are no right answers. Pick what feels true lately.',
    fields: [
      {
        key: 'stress_level', label: 'How stressed have you felt?', kind: 'slider',
        min: 0, max: 10, step: 1, anchors: ['Calm', 'Extremely stressed'],
      },
      {
        key: 'anxiety_score', label: 'How often have you felt anxious or on edge?', kind: 'slider',
        min: 0, max: 8, step: 1, anchors: ['Not at all', 'Nearly all the time'],
      },
      {
        key: 'depression_score', label: 'How often have you felt low or down?', kind: 'slider',
        min: 0, max: 7, step: 1, anchors: ['Not at all', 'Most days'],
      },
    ],
  },
  {
    id: 'support',
    title: 'Support and pressure',
    intro: 'The people and circumstances around you matter as much as workload.',
    fields: [
      {
        key: 'social_support', label: 'How supported do you feel by friends and family?', kind: 'slider',
        min: 0, max: 10, step: 1, anchors: ['No one to lean on', 'Very supported'],
      },
      {
        key: 'financial_stress', label: 'How much do money worries weigh on you?', kind: 'slider',
        min: 0, max: 10, step: 1, anchors: ['Not at all', 'Severely'],
      },
      {
        key: 'family_expectation', label: 'How much pressure do family expectations put on you?', kind: 'slider',
        min: 0, max: 10, step: 1, anchors: ['Relaxed', 'Very high'],
      },
    ],
  },
  {
    id: 'rhythm',
    title: 'Daily rhythm',
    intro: 'Sleep, movement and screens shape how much energy you have left.',
    fields: [
      {
        key: 'sleep_hours', label: 'How many hours do you sleep a night?', kind: 'slider',
        min: 3, max: 10, step: 0.5, unit: 'h', anchors: ['3 hours', '10 hours'],
      },
      {
        key: 'physical_activity', label: 'How many hours are you physically active a day?', kind: 'slider',
        min: 0, max: 7, step: 0.5, unit: 'h', anchors: ['None', '7 hours'],
      },
      {
        key: 'screen_time', label: 'How many hours of non-study screen time a day?', kind: 'slider',
        min: 1, max: 11.5, step: 0.5, unit: 'h', anchors: ['1 hour', '11.5 hours'],
      },
    ],
  },
]

export const allFields = steps.flatMap((step) => step.fields)
export const TOTAL_QUESTIONS = allFields.length

// Every answer starts empty, so a person has to set each one before moving on.
export const emptyAnswers = Object.fromEntries(allFields.map((field) => [field.key, null]))

export const isAnswered = (value) => value !== null && value !== undefined && value !== ''

export const countAnswered = (answers) => allFields.filter((field) => isAnswered(answers[field.key])).length

export const formatValue = (field, value) => {
  if (!isAnswered(value)) return 'Not answered'
  if (field.optionLabel) return field.optionLabel(value)
  if (field.kind === 'slider' && field.unit === 'h') return `${value} h`
  if (field.unit === '/ 100') return `${value} / 100`
  if (field.unit === 'years') return `${value} years`
  if (field.kind === 'slider') return `${value} of ${field.max}`
  return String(value)
}

// Snap to the field's precision and keep inside the allowed range.
export const clampToField = (field, raw) => {
  const number = Number(raw)
  if (!Number.isFinite(number)) return null
  const snapped = Math.round(number / field.step) * field.step
  const clamped = Math.min(field.max, Math.max(field.min, snapped))
  return Number(clamped.toFixed(field.step < 1 ? 1 : 0))
}

// The answers that weigh most on burnout, for the result screen.
export const pressureSignals = (answers) => {
  const signals = [
    { label: 'Exam pressure', weight: (answers.exam_pressure - 1) / 9, detail: `${answers.exam_pressure} of 10` },
    { label: 'Stress', weight: answers.stress_level / 10, detail: `${answers.stress_level} of 10` },
    { label: 'Anxiety', weight: answers.anxiety_score / 8, detail: `${answers.anxiety_score} of 8` },
    { label: 'Low mood', weight: answers.depression_score / 7, detail: `${answers.depression_score} of 7` },
    { label: 'Short sleep', weight: Math.max(0, (7 - answers.sleep_hours) / 4), detail: `${answers.sleep_hours} hours a night` },
    { label: 'Money worries', weight: answers.financial_stress / 10, detail: `${answers.financial_stress} of 10` },
    { label: 'Family expectations', weight: answers.family_expectation / 10, detail: `${answers.family_expectation} of 10` },
    { label: 'Little support', weight: (10 - answers.social_support) / 10, detail: `${answers.social_support} of 10 support` },
  ]
  return signals.filter((signal) => signal.weight > 0.45).sort((a, b) => b.weight - a.weight).slice(0, 3)
}

export const riskCopy = {
  Low: {
    headline: 'Your energy looks steady',
    body: 'Your answers look like students the model rated at low burnout risk. Keep protecting the habits that are working.',
  },
  Medium: {
    headline: 'You are running warm',
    body: 'Your answers look like students the model rated at medium risk. Small changes to sleep, workload or support now can stop it building.',
  },
  High: {
    headline: 'Your tank is running low',
    body: 'Your answers look like students the model rated at high risk. Please talk to someone you trust or a counsellor. You do not have to handle this alone.',
  },
}
