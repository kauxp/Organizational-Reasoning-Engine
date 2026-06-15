import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { getAnalyticsSummary, getLearningEvents } from '../api/client';

function TrendChart({ events }) {
  if (events.length < 2) return null;

  const W = 600, H = 120, PAD = 16;
  const innerW = W - PAD * 2;
  const innerH = H - PAD * 2;
  const xs = events.map((_, i) => PAD + (i / (events.length - 1)) * innerW);
  const y = val => PAD + (1 - val) * innerH;
  const line = pts => pts.map((p, i) => `${i === 0 ? 'M' : 'L'}${p[0]},${p[1]}`).join(' ');

  const v1pts = events.map((e, i) => [xs[i], y(e.v1_similarity)]);
  const v2pts = events.filter(e => e.v2_similarity != null && e.improvement_delta !== 0)
    .map(e => [xs[events.indexOf(e)], y(e.v2_similarity)]);

  return (
    <div className="card" style={{ padding: '16px 20px', marginBottom: 16 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
        <p style={{ fontSize: '0.82rem', fontWeight: 500 }}>Fact recall over cycles</p>
        <div style={{ display: 'flex', gap: 16, fontSize: '0.72rem', color: 'var(--text-muted)' }}>
          <span><span style={{ display: 'inline-block', width: 10, height: 2, background: 'var(--primary)', marginRight: 5, verticalAlign: 'middle' }} />V1</span>
          <span><span style={{ display: 'inline-block', width: 10, height: 2, background: 'var(--success)', marginRight: 5, verticalAlign: 'middle', borderTop: '2px dashed var(--success)' }} />V2</span>
        </div>
      </div>
      <svg viewBox={`0 0 ${W} ${H}`} style={{ width: '100%', height: 'auto', display: 'block' }}>
        {[0, 0.5, 1].map(v => (
          <g key={v}>
            <line x1={PAD} y1={y(v)} x2={W - PAD} y2={y(v)} stroke="#e5e7eb" strokeWidth="1" />
            <text x={PAD - 4} y={y(v) + 4} textAnchor="end" fontSize="9" fill="#9ca3af">{(v * 100).toFixed(0)}%</text>
          </g>
        ))}
        {v1pts.length > 1 && <path d={line(v1pts)} fill="none" stroke="var(--primary)" strokeWidth="1.5" strokeLinejoin="round" />}
        {v2pts.length > 1 && <path d={line(v2pts)} fill="none" stroke="var(--success)" strokeWidth="1.5" strokeLinejoin="round" strokeDasharray="4 2" />}
        {v1pts.map(([x, yy], i) => <circle key={i} cx={x} cy={yy} r="3" fill="var(--primary)" />)}
        {v2pts.map(([x, yy], i) => <circle key={i} cx={x} cy={yy} r="3" fill="var(--success)" />)}
      </svg>
    </div>
  );
}

function FactBreakdown({ gapJson }) {
  const [open, setOpen] = useState(false);
  if (!gapJson) return null;
  let gap;
  try { gap = JSON.parse(gapJson); } catch { return null; }

  const missing = gap.missing_facts || [];
  const hallucinated = gap.hallucinated_facts || [];
  if (!missing.length && !hallucinated.length) return null;

  return (
    <div style={{ marginTop: 6 }}>
      <button onClick={e => { e.stopPropagation(); setOpen(o => !o); }}
        style={{ background: 'none', border: 'none', cursor: 'pointer', color: 'var(--text-muted)', fontSize: '0.72rem', padding: 0 }}>
        {open ? '▾' : '▸'} details
      </button>
      {open && (
        <div style={{ marginTop: 6, paddingLeft: 8, borderLeft: '2px solid var(--border)' }}>
          {missing.map((f, i) => (
            <p key={i} style={{ fontSize: '0.75rem', color: 'var(--danger)', marginBottom: 2 }}>− {f}</p>
          ))}
          {hallucinated.map((f, i) => (
            <p key={i} style={{ fontSize: '0.75rem', color: '#d97706', marginBottom: 2 }}>~ {f}</p>
          ))}
        </div>
      )}
    </div>
  );
}

function EventRow({ event }) {
  const navigate = useNavigate();
  const delta = event.improvement_delta;

  let precision = null;
  if (event.gap_json) {
    try {
      const g = JSON.parse(event.gap_json);
      const m = (g.matched_facts || []).length;
      const h = (g.hallucinated_facts || []).length;
      precision = m + h > 0 ? m / (m + h) : 1.0;
    } catch {}
  }

  return (
    <tr style={{ borderTop: '1px solid var(--border)', verticalAlign: 'top' }}>
      <td style={{ padding: '10px 16px' }}>
        <span
          onClick={() => navigate(`/question/${event.question_id}`)}
          style={{ cursor: 'pointer', color: 'var(--primary)', fontSize: '0.82rem' }}>
          #{event.question_id}
        </span>
      </td>
      <td style={{ padding: '10px 16px', fontSize: '0.82rem' }}>
        {(event.v1_similarity * 100).toFixed(0)}%
      </td>
      <td style={{ padding: '10px 16px', fontSize: '0.82rem' }}>
        {precision != null ? `${(precision * 100).toFixed(0)}%` : '—'}
      </td>
      <td style={{ padding: '10px 16px', fontSize: '0.82rem' }}>
        {event.v2_similarity != null && event.improvement_delta !== 0
          ? `${(event.v2_similarity * 100).toFixed(0)}%`
          : '—'}
      </td>
      <td style={{ padding: '10px 16px' }}>
        {delta != null && delta !== 0 ? (
          <span className={`delta-badge ${delta >= 0 ? 'delta-positive' : 'delta-negative'}`}>
            {delta >= 0 ? '+' : ''}{(delta * 100).toFixed(0)}%
          </span>
        ) : '—'}
        <FactBreakdown gapJson={event.gap_json} />
      </td>
      <td style={{ padding: '10px 16px', color: 'var(--text-muted)', fontSize: '0.78rem' }}>
        {new Date(event.created_at).toLocaleDateString()}
      </td>
    </tr>
  );
}

export default function Analytics() {
  const [summary, setSummary] = useState(null);
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([getAnalyticsSummary(), getLearningEvents()])
      .then(([s, e]) => { setSummary(s); setEvents(e); })
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div style={{ maxWidth: 800, margin: '60px auto', textAlign: 'center', color: 'var(--text-muted)' }}>Loading…</div>;

  const sorted = [...events].sort((a, b) => new Date(a.created_at) - new Date(b.created_at));

  return (
    <div style={{ maxWidth: 800, margin: '0 auto', padding: '32px 20px' }}>
      <h1 style={{ fontSize: '1.1rem', fontWeight: 600, marginBottom: 20 }}>Analytics</h1>

      {summary && (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 10, marginBottom: 20 }}>
          {[
            { label: 'Questions', value: summary.total_questions, color: 'var(--text)' },
            { label: 'Fact Recall (V1)', value: `${(summary.avg_v1_fact_recall * 100).toFixed(1)}%`, color: 'var(--primary)' },
            { label: 'Fact Precision (V1)', value: `${(summary.avg_v1_fact_precision * 100).toFixed(1)}%`, color: 'var(--primary)' },
            { label: 'Avg Recall Δ', value: summary.completed_cycles > 0 ? `${summary.avg_improvement_delta >= 0 ? '+' : ''}${(summary.avg_improvement_delta * 100).toFixed(1)}%` : '—', color: summary.avg_improvement_delta >= 0 ? 'var(--success)' : 'var(--danger)' },
          ].map(({ label, value, color }) => (
            <div key={label} className="card" style={{ padding: '14px 16px' }}>
              <div style={{ fontSize: '1.3rem', fontWeight: 600, color, lineHeight: 1 }}>{value}</div>
              <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', marginTop: 4, textTransform: 'uppercase', letterSpacing: '0.05em' }}>{label}</div>
            </div>
          ))}
        </div>
      )}

      <TrendChart events={sorted} />

      <div className="card" style={{ overflow: 'hidden' }}>
        <div style={{ padding: '12px 16px', borderBottom: '1px solid var(--border)' }}>
          <p style={{ fontSize: '0.82rem', fontWeight: 500 }}>Learning events ({events.length})</p>
        </div>
        {events.length === 0 ? (
          <div style={{ padding: 40, textAlign: 'center', color: 'var(--text-muted)', fontSize: '0.875rem' }}>
            No learning events yet. Submit a question and provide an expert answer to start.
          </div>
        ) : (
          <table style={{ width: '100%', borderCollapse: 'collapse' }}>
            <thead>
              <tr style={{ borderBottom: '1px solid var(--border)' }}>
                {['#', 'Recall (V1)', 'Precision (V1)', 'Recall (V2)', 'Δ Recall', 'Date'].map(h => (
                  <th key={h} style={{ padding: '8px 16px', textAlign: 'left', fontSize: '0.7rem', fontWeight: 600, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.05em' }}>{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {events.map(e => <EventRow key={e.id} event={e} />)}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}
