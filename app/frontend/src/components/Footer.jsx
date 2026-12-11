export default function Footer() {
  return (
    <footer className="footer">
      <div className="footer-inner">
        <div className="footer-disclaimer">
          <h2>For education only, not for medical use</h2>
          <p>
            This is a university student project built to learn machine learning. It is not a medical device and
            cannot diagnose burnout, depression, anxiety or any other condition. The models were trained on a
            synthetic (artificially generated) dataset, not on real student or patient records, so treat every
            result as a demonstration.
          </p>
          <p>
            If you are struggling, please talk to someone. In Sri Lanka you can call <a href="tel:1333">1333</a> (CCCline)
            or <a href="tel:1926">1926</a> (National Mental Health Helpline), free and 24 hours a day. In an emergency,
            call <a href="tel:1990">1990</a> for an ambulance.
          </p>
        </div>
        <div className="footer-meta">
          <p>IT2011 Artificial Intelligence and Machine Learning, SLIIT, 2026</p>
          <p>Your answers are sent only to make one prediction and are never stored.</p>
        </div>
      </div>
    </footer>
  )
}
