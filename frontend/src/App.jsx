import { useRef, useState } from 'react'
import './App.css'

const API_URL = 'http://127.0.0.1:8000'

const MODES = {
  file: {
    label: 'File',
    endpoint: '/predict',
    accept: undefined,
    hint: '.exe, .dll, or any binary file',
  },
  image: {
    label: 'Image',
    endpoint: '/predict-image',
    accept: 'image/*',
    hint: 'A grayscale malware-image sample (.png, .jpg, ...)',
  },
}

function App() {
  const [mode, setMode] = useState('file')
  const [file, setFile] = useState(null)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)
  const [loading, setLoading] = useState(false)
  const [isDragging, setIsDragging] = useState(false)
  const fileInputRef = useRef(null)

  function switchMode(nextMode) {
    if (nextMode === mode) return
    setMode(nextMode)
    setFile(null)
    setResult(null)
    setError(null)
    if (fileInputRef.current) fileInputRef.current.value = ''
  }

  function selectFile(selected) {
    if (!selected) return
    setFile(selected)
    setResult(null)
    setError(null)
  }

  function handleDrop(e) {
    e.preventDefault()
    setIsDragging(false)
    selectFile(e.dataTransfer.files?.[0])
  }

  async function handleAnalyze() {
    if (!file) return
    setLoading(true)
    setError(null)
    setResult(null)

    try {
      const formData = new FormData()
      formData.append('file', file)

      const response = await fetch(`${API_URL}${MODES[mode].endpoint}`, {
        method: 'POST',
        body: formData,
      })

      if (!response.ok) {
        const body = await response.json().catch(() => ({}))
        throw new Error(body.detail || `Request failed (${response.status})`)
      }

      setResult(await response.json())
    } catch (err) {
      setError(err.message || 'Something went wrong while analyzing the file.')
    } finally {
      setLoading(false)
    }
  }

  function reset() {
    setFile(null)
    setResult(null)
    setError(null)
    if (fileInputRef.current) fileInputRef.current.value = ''
  }

  return (
    <div className="page">
      <header className="header">
        <h1>MalVision</h1>
        <p>Binary-to-image malware family classification, powered by a CNN.</p>
      </header>

      <main className="card">
        <div className="tabs" role="tablist">
          {Object.entries(MODES).map(([key, config]) => (
            <button
              key={key}
              type="button"
              role="tab"
              aria-selected={mode === key}
              className={`tab ${mode === key ? 'tab--active' : ''}`}
              onClick={() => switchMode(key)}
              disabled={loading}
            >
              {config.label}
            </button>
          ))}
        </div>

        <div
          className={`dropzone ${isDragging ? 'dropzone--active' : ''}`}
          onDragOver={(e) => {
            e.preventDefault()
            setIsDragging(true)
          }}
          onDragLeave={() => setIsDragging(false)}
          onDrop={handleDrop}
          onClick={() => fileInputRef.current?.click()}
        >
          <input
            ref={fileInputRef}
            type="file"
            accept={MODES[mode].accept}
            hidden
            onChange={(e) => selectFile(e.target.files?.[0])}
          />
          {file ? (
            <p className="dropzone__filename">{file.name}</p>
          ) : (
            <>
              <p>Drag & drop a file here, or click to browse</p>
              <p className="dropzone__hint">{MODES[mode].hint}</p>
            </>
          )}
        </div>

        <div className="actions">
          <button onClick={handleAnalyze} disabled={!file || loading}>
            {loading ? 'Analyzing…' : 'Analyze file'}
          </button>
          {(file || result) && (
            <button className="button--secondary" onClick={reset} disabled={loading}>
              Reset
            </button>
          )}
        </div>

        {error && <div className="error">{error}</div>}

        {result && (
          <div className="result">
            <div className="result__main">
              <img
                className="result__image"
                src={result.image_preview}
                alt="Generated grayscale representation of the uploaded file"
              />
              <div className="result__summary">
                <span className="result__label">Predicted family</span>
                <span className="result__family">{result.predicted_family}</span>
                <span className="result__confidence">
                  {(result.confidence * 100).toFixed(2)}% confidence
                </span>
                <dl className="result__meta">
                  <dt>File</dt>
                  <dd>{result.filename}</dd>
                  <dt>Size</dt>
                  <dd>{result.file_size_bytes.toLocaleString()} bytes</dd>
                  <dt>Image size</dt>
                  <dd>
                    {result.generated_image_size[0]}×{result.generated_image_size[1]}
                  </dd>
                </dl>
              </div>
            </div>

            <div className="result__top">
              <h2>Top predictions</h2>
              <ul>
                {result.top_predictions.map((p) => (
                  <li key={p.family}>
                    <span className="bar-label">{p.family}</span>
                    <div className="bar-track">
                      <div
                        className="bar-fill"
                        style={{ width: `${p.confidence * 100}%` }}
                      />
                    </div>
                    <span className="bar-value">{(p.confidence * 100).toFixed(1)}%</span>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        )}
      </main>

      <footer className="footer">
        Model classifies among 25 known Malimg malware families.
      </footer>
    </div>
  )
}

export default App
