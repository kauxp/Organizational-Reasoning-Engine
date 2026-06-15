import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { getQuestion, submitExpertAnswer } from '../api/client';

function ConfidenceBadge({ confidence }) {
  if (!confidence) return null;
  return (
    <span className={`confidence-${confidence}`} style={{ fontSize: '0.75rem', fontWeight: 500 }}>
      {confidence} confidence
    </span>
  );
}

function ReasoningTrace({ trace = [] }) {
  const [open, setOpen] = useState(false);
  if (!trace.length) return null;
  return (
    <div style={{ marginTop: 10 }}>
      <button onClick={() => setOpen(o => !o)} style={{ background: 'none', border: 'none', cursor: 'pointer', color: 'var(--text-secondary)', fontSize: '0.8rem', padding: 0 }}>
        {open ? '▾' : '▸'} Reasoning trace ({trace.length} steps)
      </button>
      {open && (
        <div style={{ marginTop: 8 }} className="fade-in">
          {trace.map((step, i) => <div key={i} className="trace-step">{step}</div>)}
        </div>
      )}
    </div>
  );
}

function EvidenceList({ evidence = [] }) {
  const [open, setOpen] = useState(false);
  if (!evidence.length) return null;
  return (
    <div style={{ marginTop: 8 }}>
      <button onClick={() => setOpen(o => !o)} style={{ background: 'none', border: 'none', cursor: 'pointer', color: 'var(--text-secondary)', fontSize: '0.8rem', padding: 0 }}>
        {open ? '▾' : '▸'} {evidence.length} evidence source{evidence.length !== 1 ? 's' : ''}
      </button>
      {open && (
        <div style={{ marginTop: 8, display: 'flex', flexDirection: 'column', gap: 6 }} className="fade-in">
          {evidence.map((e, i) => (
            <div key={i} style={{ background: 'var(--bg)', border: '1px solid var(--border)', borderRadius: 6, padding: '8px 12px' }}>
              <div style={{ display: 'flex', gap: 8, marginBottom: 4, fontSize: '0.72rem', color: 'var(--text-muted)' }}>
                <span style={{ fontWeight: 600, color: 'var(--primary)' }}>{e.source}</span>
                <span className="mono">{e.doc_id}</span>
              </div>
              <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', lineHeight: 1.5 }}>"{e.excerpt}"</p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

function AnswerPanel({ title, answerData, badge }) {
  if (!answerData) return null;
  let parsed = null;
  try { parsed = JSON.parse(answerData.answer_json); } catch {}
  if (!parsed) return null;

  return (
    <div className="card" style={{ padding: '16px 20px' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 10 }}>
        <span style={{ fontSize: '0.72rem', fontWeight: 600, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.05em' }}>{title}</span>
        {badge}
        <span style={{ marginLeft: 'auto' }}><ConfidenceBadge confidence={parsed.confidence} /></span>
      </div>
      <p style={{ fontSize: '0.9rem', lineHeight: 1.65, color: 'var(--text)' }}>{parsed.answer}</p>
      {parsed.gaps_noted?.length > 0 && (
        <div style={{ marginTop: 10, borderTop: '1px solid var(--border)', paddingTop: 10 }}>
          {parsed.gaps_noted.map((g, i) => (
            <p key={i} style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginBottom: 3 }}>— {g}</p>
          ))}
        </div>
      )}
      <ReasoningTrace trace={parsed.reasoning_trace} />
      <EvidenceList evidence={parsed.evidence_used} />
    </div>
  );
}

function SimilarityBar({ label, value, color }) {
  if (value == null) return null;
  const pct = (value * 100).toFixed(1);
  return (
    <div style={{ marginBottom: 10 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 4, fontSize: '0.8rem' }}>
        <span style={{ color: 'var(--text-secondary)' }}>{label}</span>
        <span style={{ color, fontWeight: 600 }}>{pct}%</span>
      </div>
      <div style={{ height: 5, background: 'var(--border)', borderRadius: 3, overflow: 'hidden' }}>
        <div style={{ width: `${pct}%`, height: '100%', background: color, borderRadius: 3, transition: 'width 0.5s ease' }} />
      </div>
    </div>
  );
}

export default function QuestionDetail() {
  const { id } = useParams();
  const navigate = useNavigate();

  const [detail, setDetail] = useState(null);
  const [loading, setLoading] = useState(true);
  const [expertText, setExpertText] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    getQuestion(id)
      .then(setDetail)
      .catch(() => setError('Could not load question.'))
      .finally(() => setLoading(false));
  }, [id]);

  const handleExpertSubmit = async (e) => {
    e.preventDefault();
    if (!expertText.trim()) return;
    setSubmitting(true);
    setError(null);
    try {
      const updated = await submitExpertAnswer(id, expertText.trim());
      setExpertText('');
      setDetail(updated);
    } catch (err) {
      setError(err.response?.data?.detail || 'Submission failed');
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) return <div style={{ maxWidth: 760, margin: '60px auto', textAlign: 'center', color: 'var(--text-muted)' }}>Loading…</div>;
  if (!detail) return <div style={{ maxWidth: 760, margin: '60px auto', textAlign: 'center', color: 'var(--danger)' }}>{error || 'Question not found.'}</div>;

  if (detail.question.status === 'failed') return (
    <div style={{ maxWidth: 760, margin: '0 auto', padding: '28px 20px' }}>
      <button onClick={() => navigate('/')} style={{ background: 'none', border: 'none', color: 'var(--primary)', cursor: 'pointer', fontSize: '0.85rem', marginBottom: 20, padding: 0 }}>
        ← Back
      </button>
      <div className="card" style={{ padding: '16px 20px', marginBottom: 12 }}>
        <p style={{ fontSize: '1rem', color: 'var(--text)' }}>{detail.question.text}</p>
      </div>
      <div className="card" style={{ padding: '16px 20px', borderColor: '#fca5a5' }}>
        <p style={{ color: 'var(--danger)', fontWeight: 600, marginBottom: 4 }}>Generation failed</p>
        <p style={{ color: 'var(--text-secondary)', fontSize: '0.85rem' }}>Something went wrong while processing this question. Please submit it again.</p>
      </div>
    </div>
  );

  const { question, v1_answer, v2_answer, expert_answer, learning_event } = detail;
  const learnedPattern = learning_event
    ? (() => { try { return JSON.parse(learning_event.pattern_json); } catch { return null; } })()
    : null;

  return (
    <div style={{ maxWidth: 760, margin: '0 auto', padding: '28px 20px' }}>
      <button onClick={() => navigate('/')} style={{ background: 'none', border: 'none', color: 'var(--primary)', cursor: 'pointer', fontSize: '0.85rem', marginBottom: 20, padding: 0 }}>
        ← Back
      </button>

      <div className="card" style={{ padding: '16px 20px', marginBottom: 16 }}>
        <p style={{ fontSize: '1rem', fontWeight: 500, lineHeight: 1.6, color: 'var(--text)' }}>{question.text}</p>
      </div>

      {v1_answer && (
        <div style={{ marginBottom: 12 }} className="fade-in">
          <AnswerPanel title="V1 Answer" answerData={v1_answer} />
        </div>
      )}

      {v1_answer && !expert_answer && !v2_answer && (
        <form onSubmit={handleExpertSubmit} style={{ marginBottom: 16 }} className="fade-in">
          <div className="card" style={{ padding: '16px 20px' }}>
            <p style={{ fontSize: '0.8rem', fontWeight: 600, color: 'var(--text)', marginBottom: 10 }}>Expert Answer</p>
            <textarea
              id="expert-answer-input"
              className="field"
              rows={4}
              placeholder="Provide the correct, authoritative answer…"
              value={expertText}
              onChange={(e) => setExpertText(e.target.value)}
              disabled={submitting}
              style={{ marginBottom: 10 }}
            />
            {error && <p style={{ color: 'var(--danger)', fontSize: '0.82rem', marginBottom: 8 }}>{error}</p>}
            <button id="submit-expert-btn" type="submit" className="btn-primary" disabled={submitting || !expertText.trim()}>
              {submitting ? 'Running gap analysis & generating V2…' : 'Submit Expert Answer →'}
            </button>
          </div>
        </form>
      )}

      {expert_answer && (
        <div className="card fade-in" style={{ padding: '16px 20px', marginBottom: 12 }}>
          <p style={{ fontSize: '0.72rem', fontWeight: 600, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.05em', marginBottom: 8 }}>Expert Answer</p>
          <p style={{ fontSize: '0.9rem', lineHeight: 1.65, color: 'var(--text)' }}>{expert_answer.text}</p>
        </div>
      )}

      {learning_event && (
        <div className="card fade-in" style={{ padding: '16px 20px', marginBottom: 12 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 12 }}>
            <p style={{ fontSize: '0.72rem', fontWeight: 600, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.05em' }}>Learning Scorecard</p>
            {learning_event.improvement_delta != null && (
              <span className={`delta-badge ${learning_event.improvement_delta >= 0 ? 'delta-positive' : 'delta-negative'}`}>
                {learning_event.improvement_delta >= 0 ? '+' : ''}{(learning_event.improvement_delta * 100).toFixed(1)}%
              </span>
            )}
          </div>
          <SimilarityBar label="V1 similarity" value={learning_event.v1_similarity} color="var(--primary)" />
          <SimilarityBar label="V2 similarity" value={learning_event.v2_similarity} color="var(--success)" />
          {learnedPattern && (
            <div style={{ marginTop: 10, padding: '10px 12px', background: 'var(--bg)', border: '1px solid var(--border)', borderRadius: 6 }}>
              <p style={{ fontSize: '0.72rem', fontWeight: 600, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.05em', marginBottom: 4 }}>Learned Pattern</p>
              <p style={{ fontSize: '0.82rem', color: 'var(--text-secondary)', lineHeight: 1.5 }}>{learnedPattern.pattern_description}</p>
            </div>
          )}
        </div>
      )}

      {v2_answer && (
        <div className="fade-in">
          <AnswerPanel
            title="V2 Answer (Post-Learning)"
            answerData={v2_answer}
            badge={learning_event?.improvement_delta != null && (
              <span className={`delta-badge ${learning_event.improvement_delta >= 0 ? 'delta-positive' : 'delta-negative'}`}>
                {learning_event.improvement_delta >= 0 ? '+' : ''}{(learning_event.improvement_delta * 100).toFixed(1)}%
              </span>
            )}
          />
        </div>
      )}
    </div>
  );
}
