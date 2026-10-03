export const groups = [
  {
    id: 'profile',
    kicker: '01 / Profile',
    title: 'A little about you',
    description: 'Basic context helps the model compare your responses appropriately.',
    fields: [
      { key: 'age', label: 'Age', type: 'number', min: 17, max: 29, step: 1, unit: 'years' },
      { key: 'gender', label: 'Gender', type: 'select', options: ['Female', 'Male', 'Other'] },
      { key: 'academic_year', label: 'Academic year', type: 'select', options: [1, 2, 3, 4], optionLabel: (v) => `Year ${v}` },
    ],
  },
  {
    id: 'academic',
    kicker: '02 / Academic load',
    title: 'How study feels right now',
    description: 'Think about a typical day over the past two weeks.',
    fields: [
      { key: 'study_hours_per_day', label: 'Daily study time', min: 0, max: 11.5, step: 0.5, unit: 'hours' },
      { key: 'exam_pressure', label: 'Exam pressure', min: 1, max: 10, step: 1, scale: true },
      { key: 'academic_performance', label: 'Academic performance', min: 50, max: 90, step: 0.1, unit: '/ 100' },
    ],
  },
  {
    id: 'wellbeing',
    kicker: '03 / Wellbeing',
    title: 'Check in with yourself',
    description: 'There are no right answers. Choose the rating that feels most accurate.',
    fields: [
      { key: 'stress_level', label: 'Stress level', min: 0, max: 10, step: 1, scale: true },
      { key: 'anxiety_score', label: 'Anxiety level', min: 0, max: 8, step: 1, scale: true },
      { key: 'depression_score', label: 'Low mood level', min: 0, max: 7, step: 1, scale: true },
      { key: 'social_support', label: 'Social support', min: 0, max: 10, step: 1, scale: true, positive: true },
      { key: 'financial_stress', label: 'Financial stress', min: 0, max: 10, step: 1, scale: true },
      { key: 'family_expectation', label: 'Family expectations', min: 0, max: 10, step: 1, scale: true },
    ],
  },
  {
    id: 'lifestyle',
    kicker: '04 / Daily rhythm',
    title: 'Your day-to-day balance',
    description: 'Lifestyle patterns can reveal useful protective or pressure factors.',
    fields: [
      { key: 'sleep_hours', label: 'Daily sleep', min: 3, max: 10, step: 0.5, unit: 'hours' },
      { key: 'physical_activity', label: 'Physical activity', min: 0, max: 7, step: 0.5, unit: 'hours' },
      { key: 'screen_time', label: 'Daily screen time', min: 1, max: 11.5, step: 0.5, unit: 'hours' },
    ],
  },
]

export const defaults = {
  age: 21,
  gender: 'Female',
  academic_year: 2,
  study_hours_per_day: 4.5,
  exam_pressure: 5,
  academic_performance: 72,
  stress_level: 5,
  anxiety_score: 3,
  depression_score: 2,
  sleep_hours: 7,
  physical_activity: 1.5,
  social_support: 6,
  screen_time: 5,
  financial_stress: 4,
  family_expectation: 5,
}

export const insightsFor = (values) => {
  const factors = [
    { label: 'Exam pressure', value: values.exam_pressure / 10, detail: `${values.exam_pressure}/10 reported pressure` },
    { label: 'Stress load', value: values.stress_level / 10, detail: `${values.stress_level}/10 stress rating` },
    { label: 'Sleep balance', value: Math.max(0, (7 - values.sleep_hours) / 4), detail: `${values.sleep_hours} hours of sleep` },
    { label: 'Anxiety level', value: values.anxiety_score / 8, detail: `${values.anxiety_score}/8 anxiety rating` },
    { label: 'Screen time', value: Math.max(0, (values.screen_time - 3) / 8.5), detail: `${values.screen_time} hours per day` },
  ]
  return factors.sort((a, b) => b.value - a.value).slice(0, 3)
}
