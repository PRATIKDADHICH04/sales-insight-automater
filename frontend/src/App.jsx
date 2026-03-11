import { useState } from 'react';

const API_URL = import.meta.env.VITE_API_URL || '';

function App() {
  const [file, setFile] = useState(null);
  const [email, setEmail] = useState('');
  const [status, setStatus] = useState('idle'); // idle | loading | success | error
  const [result, setResult] = useState(null);
  const [errorMsg, setErrorMsg] = useState('');
  const [dragActive, setDragActive] = useState(false);

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') setDragActive(true);
    else if (e.type === 'dragleave') setDragActive(false);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      setFile(e.dataTransfer.files[0]);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!file || !email) return;

    setStatus('loading');
    setErrorMsg('');
    setResult(null);

    const formData = new FormData();
    formData.append('file', file);
    formData.append('email', email);

    try {
      const res = await fetch(`${API_URL}/upload`, {
        method: 'POST',
        body: formData,
      });

      const data = await res.json();

      if (!res.ok) {
        throw new Error(data.detail || 'Something went wrong');
      }

      setResult(data);
      setStatus('success');
    } catch (err) {
      setErrorMsg(err.message);
      setStatus('error');
    }
  };

  const resetForm = () => {
    setFile(null);
    setEmail('');
    setStatus('idle');
    setResult(null);
    setErrorMsg('');
  };

  return (
    <div className="app">
      {/* Background animated blobs */}
      <div className="bg-blob blob-1" />
      <div className="bg-blob blob-2" />
      <div className="bg-blob blob-3" />

      <header className="header">
        <div className="logo">
          <span className="logo-icon">📊</span>
          <h1>Sales Insight Automator</h1>
        </div>
        <p className="subtitle">
          Upload your sales data and get an AI-powered executive summary delivered to your inbox.
        </p>
      </header>

      <main className="main">
        <div className="card">
          {status === 'idle' || status === 'loading' ? (
            <form onSubmit={handleSubmit} className="form">
              {/* File upload zone */}
              <div
                className={`drop-zone ${dragActive ? 'drag-active' : ''} ${file ? 'has-file' : ''}`}
                onDragEnter={handleDrag}
                onDragLeave={handleDrag}
                onDragOver={handleDrag}
                onDrop={handleDrop}
                onClick={() => document.getElementById('file-input').click()}
              >
                <input
                  id="file-input"
                  type="file"
                  accept=".csv,.xlsx"
                  onChange={(e) => setFile(e.target.files[0])}
                  hidden
                />
                {file ? (
                  <div className="file-info">
                    <span className="file-icon">📄</span>
                    <span className="file-name">{file.name}</span>
                    <span className="file-size">
                      ({(file.size / 1024).toFixed(1)} KB)
                    </span>
                    <button
                      type="button"
                      className="file-remove"
                      onClick={(e) => {
                        e.stopPropagation();
                        setFile(null);
                      }}
                    >
                      ✕
                    </button>
                  </div>
                ) : (
                  <div className="drop-zone-content">
                    <span className="upload-icon">⬆️</span>
                    <p className="drop-text">
                      Drag & drop your <strong>.csv</strong> or{' '}
                      <strong>.xlsx</strong> file here
                    </p>
                    <p className="drop-hint">or click to browse</p>
                  </div>
                )}
              </div>

              {/* Email input */}
              <div className="input-group">
                <label htmlFor="email-input">Recipient Email</label>
                <div className="input-wrapper">
                  <span className="input-icon">✉️</span>
                  <input
                    id="email-input"
                    type="email"
                    placeholder="executive@company.com"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    required
                  />
                </div>
              </div>

              {/* Submit */}
              <button
                type="submit"
                className="btn-submit"
                disabled={!file || !email || status === 'loading'}
              >
                {status === 'loading' ? (
                  <span className="loading-content">
                    <span className="spinner" />
                    Generating insights…
                  </span>
                ) : (
                  <>🚀 Generate & Send Summary</>
                )}
              </button>
            </form>
          ) : status === 'success' ? (
            <div className="result-panel success-panel">
              <div className="result-icon">✅</div>
              <h2>Summary Sent!</h2>
              <p className="result-msg">{result?.message}</p>

              {result?.statistics && (
                <div className="stats-grid">
                  <div className="stat-card">
                    <span className="stat-label">Total Revenue</span>
                    <span className="stat-value">
                      ${result.statistics.total_revenue?.toLocaleString() ?? 'N/A'}
                    </span>
                  </div>
                  <div className="stat-card">
                    <span className="stat-label">Units Sold</span>
                    <span className="stat-value">
                      {result.statistics.total_units_sold?.toLocaleString() ?? 'N/A'}
                    </span>
                  </div>
                  <div className="stat-card">
                    <span className="stat-label">Best Region</span>
                    <span className="stat-value">
                      {result.statistics.best_performing_region ?? 'N/A'}
                    </span>
                  </div>
                  <div className="stat-card">
                    <span className="stat-label">Top Category</span>
                    <span className="stat-value">
                      {result.statistics.best_product_category ?? 'N/A'}
                    </span>
                  </div>
                </div>
              )}

              <button className="btn-reset" onClick={resetForm}>
                ↻ Upload Another File
              </button>
            </div>
          ) : (
            <div className="result-panel error-panel">
              <div className="result-icon">❌</div>
              <h2>Something Went Wrong</h2>
              <p className="result-msg">{errorMsg}</p>
              <button className="btn-reset" onClick={resetForm}>
                ↻ Try Again
              </button>
            </div>
          )}
        </div>
      </main>

      <footer className="footer">
        <p>
          Powered by <strong>Google Gemini AI</strong> &middot; Built with FastAPI
          &amp; React
        </p>
      </footer>
    </div>
  );
}

export default App;
