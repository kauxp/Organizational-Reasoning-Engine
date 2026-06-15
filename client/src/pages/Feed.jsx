import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { listQuestions, submitQuestion } from '../api/client';
import QuestionCard from '../components/QuestionCard';

export default function Feed() {
  const [questions, setQuestions] = useState([]);
  const [text, setText] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const navigate = useNavigate();

  useEffect(() => {
    listQuestions().then(setQuestions).catch(() => {});
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!text.trim()) return;
    setLoading(true);
    setError(null);
    try {
      const detail = await submitQuestion(text.trim());
      setText('');
      setQuestions((prev) => [detail.question, ...prev]);
      navigate(`/question/${detail.question.id}`);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to submit question');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ maxWidth: 720, margin: '0 auto', padding: '32px 20px' }}>
      <div style={{ marginBottom: 24 }}>
        <h1 style={{ fontSize: '1.25rem', fontWeight: 600, color: 'var(--text)', marginBottom: 12 }}>Question Feed</h1>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
          {[
            'Why was the v2.3.1 release delayed?',
            'Who owns the payments-service?',
            'What caused the INC-2024-07 incident?',
            'Which ADR covers the auth migration?',
            'What changed in the last hotfix deploy?',
          ].map((q) => (
            <button
              key={q}
              onClick={() => setText(q)}
              style={{
                background: 'var(--bg)', border: '1px solid var(--border)', borderRadius: 5,
                padding: '4px 10px', fontSize: '0.78rem', color: 'var(--text-secondary)',
                cursor: 'pointer', lineHeight: 1.4,
              }}
              onMouseEnter={e => { e.currentTarget.style.borderColor = 'var(--primary)'; e.currentTarget.style.color = 'var(--primary)'; }}
              onMouseLeave={e => { e.currentTarget.style.borderColor = 'var(--border)'; e.currentTarget.style.color = 'var(--text-secondary)'; }}
            >
              {q}
            </button>
          ))}
        </div>
      </div>

      <form onSubmit={handleSubmit} style={{ marginBottom: 24 }}>
        <textarea
          id="question-input"
          className="field"
          rows={3}
          placeholder="e.g. Why was the v2.3.1 release delayed? Who owns the payments-service?"
          value={text}
          onChange={(e) => setText(e.target.value)}
          disabled={loading}
          style={{ marginBottom: 8 }}
        />
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          {error && <span style={{ color: 'var(--danger)', fontSize: '0.82rem' }}>{error}</span>}
          <span style={{ flex: 1 }} />
          <button id="submit-question-btn" type="submit" className="btn-primary" disabled={loading || !text.trim()}>
            {loading ? 'Generating…' : 'Ask →'}
          </button>
        </div>
      </form>

      <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
        {questions.length === 0 && (
          <p style={{ textAlign: 'center', padding: '40px 0', color: 'var(--text-muted)', fontSize: '0.875rem' }}>
            No questions yet.
          </p>
        )}
        {questions.map((q) => (
          <QuestionCard key={q.id} question={q} onClick={() => navigate(`/question/${q.id}`)} />
        ))}
      </div>
    </div>
  );
}
