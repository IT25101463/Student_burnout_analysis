import { useEffect, useState } from 'react'
import Nav from './components/Nav'
import EnergyRing from './components/EnergyRing'
import CheckIn from './components/CheckIn'
import Footer from './components/Footer'
import { checkHealth } from './api'

const TEAM = [
  ['Dharshan S', 'IT25100604'],
  ['Rithika R K', 'IT25100885'],
  ['Marickar A A A', 'IT25101235'],
  ['Rasheed A A A', 'IT25101463'],
  ['Nivetha R', 'IT25101414'],
  ['Jeniviya G A', 'IT25100689'],
]

export default function App() {
  const [serverState, setServerState] = useState('checking')
  const [models, setModels] = useState({ classification: 'Logistic Regression', regression: 'Gradient Boosting' })

  // Called on page load: also wakes a sleeping free-tier server while the person reads.
  useEffect(() => {
    checkHealth(() => setServerState('waking'))
      .then((health) => {
        setServerState('ready')
        if (health?.models) setModels(health.models)
      })
      .catch(() => setServerState('offline'))
  }, [])

  return (
    <>
      <div className="aurora" aria-hidden="true"><span /><span /><span /></div>
      <Nav serverState={serverState} />

      <main id="top">
        <section className="hero">
          <div className="hero-copy">
            <h1>How full is your tank this semester?</h1>
            <p className="hero-lede">
              Fifteen quick questions about your studies, how you feel and your daily routine.
              Two machine-learning models built by our student team estimate your burnout risk in seconds.
            </p>
            <div className="hero-actions">
              <a className="button-primary" href="#check-in">Start the check-in</a>
              <a className="button-ghost" href="#how-it-works">How it works</a>
            </div>
            <p className="hero-note">About 3 minutes. Nothing you enter is stored.</p>
          </div>
          <div className="hero-ring">
            <EnergyRing mode="intro" label="Energy ring with 15 segments, one for each question">
              <span className="ring-count"><strong>15</strong></span>
              <span className="ring-caption">questions, one segment each</span>
            </EnergyRing>
          </div>
        </section>

        <section className="section" id="check-in" aria-labelledby="check-in-title">
          <div className="section-head">
            <h2 id="check-in-title">Your check-in</h2>
            <p>Answer one short step at a time. Each answer lights a segment of the ring.</p>
          </div>
          <CheckIn onServerState={setServerState} />
        </section>

        <section className="section" id="how-it-works" aria-labelledby="how-title">
          <div className="section-head">
            <h2 id="how-title">How it works</h2>
            <p>What happens between your last answer and your result.</p>
          </div>
          <ol className="how-steps">
            <li>
              <h3>You answer 15 questions</h3>
              <p>
                Your answers are rounded the way real people answer surveys, with whole-number ratings and
                half-hour times, exactly as the models saw them during training.
              </p>
            </li>
            <li>
              <h3>Two trained models read them</h3>
              <p>
                A {models.classification} classifier estimates whether your risk is low, medium or high.
                A {models.regression} model estimates your burnout score from 0 to 10.
              </p>
            </li>
            <li>
              <h3>You get an estimate, not a diagnosis</h3>
              <p>
                On 400 test students the models had never seen, the score was off by about 0.9 points on a
                10-point scale. The model is least sure about high risk, because only 24 of the 2,000 training
                students were high risk.
              </p>
            </li>
          </ol>
        </section>

        <section className="section about" id="about" aria-labelledby="about-title">
          <div className="section-head">
            <h2 id="about-title">About this project</h2>
            <p>
              A group project for IT2011 Artificial Intelligence and Machine Learning at SLIIT. Six students each
              built a preprocessing step, a classifier and a regressor. We compared all twelve models and deployed
              the ones above.
            </p>
          </div>
          <div className="about-grid">
            <div>
              <h3>The data</h3>
              <p>
                2,000 student records from a synthetic dataset, generated for teaching and research rather than
                collected from real students. Patterns in it may not match real life, so results are illustrative only.
              </p>
              <a className="text-link" href="https://github.com/IT25101463/Student_burnout_analysis" target="_blank" rel="noreferrer">
                Read the code, notebooks and report on GitHub
              </a>
            </div>
            <div>
              <h3>The team</h3>
              <ul className="team-list">
                {TEAM.map(([name, id]) => <li key={id}><span>{name}</span><small>{id}</small></li>)}
              </ul>
            </div>
          </div>
        </section>
      </main>

      <Footer />
    </>
  )
}
