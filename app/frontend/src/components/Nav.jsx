import { useEffect, useState } from 'react'
import { Menu, X } from 'lucide-react'

const LINKS = [
  { id: 'check-in', label: 'Check-in' },
  { id: 'how-it-works', label: 'How it works' },
  { id: 'about', label: 'About' },
]

const SERVER_TEXT = {
  checking: 'Connecting',
  waking: 'Waking server',
  ready: 'Model ready',
  offline: 'Server offline',
}

export default function Nav({ serverState }) {
  const [scrolled, setScrolled] = useState(false)
  const [open, setOpen] = useState(false)
  const [active, setActive] = useState('')

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 12)
    onScroll()
    window.addEventListener('scroll', onScroll, { passive: true })
    return () => window.removeEventListener('scroll', onScroll)
  }, [])

  // Highlight the link for the section that crosses the upper third of the screen.
  useEffect(() => {
    const update = () => {
      const line = window.innerHeight * 0.35
      let current = ''
      for (const link of LINKS) {
        const section = document.getElementById(link.id)
        if (section && section.getBoundingClientRect().top <= line) current = link.id
      }
      setActive(current)
    }
    update()
    window.addEventListener('scroll', update, { passive: true })
    window.addEventListener('resize', update)
    return () => {
      window.removeEventListener('scroll', update)
      window.removeEventListener('resize', update)
    }
  }, [])

  useEffect(() => {
    const onKey = (event) => { if (event.key === 'Escape') setOpen(false) }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [])

  return (
    <header className={`nav ${scrolled ? 'is-scrolled' : ''} ${open ? 'is-open' : ''}`}>
      <div className="nav-inner">
        <a className="brand" href="#top" onClick={() => setOpen(false)}>
          <span className="brand-mark" aria-hidden="true"><i /></span>
          <span>Burnout Check-in</span>
        </a>

        <nav className="nav-links" id="nav-links" aria-label="Main">
          {LINKS.map((link) => (
            <a key={link.id} href={`#${link.id}`} className={active === link.id ? 'is-active' : ''}
              aria-current={active === link.id ? 'true' : undefined} onClick={() => setOpen(false)}>
              {link.label}
            </a>
          ))}
        </nav>

        <div className="nav-end">
          <span className={`server-pill server-${serverState}`} role="status">
            <i aria-hidden="true" />{SERVER_TEXT[serverState]}
          </span>
          <button type="button" className="nav-toggle" aria-expanded={open} aria-controls="nav-links"
            aria-label={open ? 'Close menu' : 'Open menu'} onClick={() => setOpen((value) => !value)}>
            {open ? <X size={20} /> : <Menu size={20} />}
          </button>
        </div>
      </div>
    </header>
  )
}
