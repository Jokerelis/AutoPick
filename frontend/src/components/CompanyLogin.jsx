import { useState } from 'react';

export default function CompanyLogin({ onConnect }) {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      await onConnect(username.trim(), password);
      setPassword('');
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="card shadow-sm mx-auto" style={{ maxWidth: 500 }}>
      <div className="card-body p-4">
        <h3 className="mb-3">Login to AutoPick</h3>

        <form onSubmit={handleSubmit}>
          <label className="form-label">Username</label>

          <input
            type="text"
            className="form-control mb-3"
            required
            autoComplete="username"
            value={username}
            onChange={e => setUsername(e.target.value)}
          />

          <label className="form-label">Password</label>

          <input
            type="password"
            className="form-control mb-3"
            required
            autoComplete="current-password"
            value={password}
            onChange={e => setPassword(e.target.value)}
          />

          {error && (
            <div className="alert alert-danger">
              {error}
            </div>
          )}

          <button
            className="btn btn-dark w-100"
            disabled={loading}
          >
            {loading ? 'Logging in...' : 'Login'}
          </button>
        </form>
      </div>
    </div>
  );
}