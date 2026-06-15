const STATUS_LABELS = {
  pending_v1:      'Generating V1',
  awaiting_expert: 'Awaiting Expert',
  learning:        'Learning',
  complete:        'Complete',
  failed:          'Failed',
};

export default function QuestionCard({ question, onClick }) {
  const { text, status, created_at } = question;
  const time = new Date(created_at).toLocaleString();

  return (
    <button onClick={onClick} style={{ width: '100%', textAlign: 'left', background: 'none', border: 'none', cursor: 'pointer', padding: 0 }}>
      <div className="card card-hover" style={{ padding: '14px 18px' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: 12 }}>
          <p style={{ fontSize: '0.9rem', lineHeight: 1.5, color: 'var(--text)', flex: 1 }}>{text}</p>
          <span className={`status-chip status-${status}`}>
            <span className="status-dot" />
            {STATUS_LABELS[status] || status}
          </span>
        </div>
        <p style={{ fontSize: '0.72rem', color: 'var(--text-muted)', marginTop: 6 }}>{time}</p>
      </div>
    </button>
  );
}
