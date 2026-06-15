import { BrowserRouter, Routes, Route, NavLink } from 'react-router-dom';
import Feed from './pages/Feed';
import QuestionDetail from './pages/QuestionDetail';
import Analytics from './pages/Analytics';
import './index.css';

function Navbar() {
  return (
    <nav style={{
      position: 'fixed', top: 0, left: 0, right: 0, zIndex: 100,
      height: 52, display: 'flex', alignItems: 'center', gap: 24,
      padding: '0 24px',
      background: '#fff',
      borderBottom: '1px solid var(--border)',
    }}>
      <span style={{ color: 'var(--text-muted)', fontSize: '0.8rem' }}>Organizational Reasoning Engine</span>
      <div style={{ display: 'flex', gap: 4, marginLeft: 8 }}>
        {[{ to: '/', label: 'Feed' }, { to: '/analytics', label: 'Analytics' }].map(({ to, label }) => (
          <NavLink key={to} to={to} end={to === '/'}
            style={({ isActive }) => ({
              color: isActive ? 'var(--primary)' : 'var(--text-secondary)',
              textDecoration: 'none',
              fontSize: '0.875rem',
              fontWeight: 500,
              padding: '4px 10px',
              borderRadius: 5,
              background: isActive ? '#eff6ff' : 'transparent',
            })}>
            {label}
          </NavLink>
        ))}
      </div>
    </nav>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <Navbar />
      <div style={{ paddingTop: 52 }}>
        <Routes>
          <Route path="/" element={<Feed />} />
          <Route path="/question/:id" element={<QuestionDetail />} />
          <Route path="/analytics" element={<Analytics />} />
        </Routes>
      </div>
    </BrowserRouter>
  );
}
