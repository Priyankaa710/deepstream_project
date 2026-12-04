import { useEffect, useState } from 'react'
import './App.css'

function App() {
  const [data, setData] = useState({
    total_detections: 0,
    records: [],
  })
  const [status, setStatus] = useState('Connecting...')

  async function loadData() {
    try {
      const response = await fetch('/api/detections')
      if (!response.ok) throw new Error('API request failed')

      const result = await response.json()
      setData(result)
      setStatus('Connected')
    } catch (error) {
      setStatus('Backend disconnected')
      console.error(error)
    }
  }

  useEffect(() => {
    loadData()
    const interval = setInterval(loadData, 5000)
    return () => clearInterval(interval)
  }, [])

  const colors = {}
  const types = {}

  data.records.forEach((item) => {
    types[item.object_class] = (types[item.object_class] || 0) + 1
    if (item.vehicle_color) {
      colors[item.vehicle_color] = (colors[item.vehicle_color] || 0) + 1
    }
  })

  return (
    <div className="dashboard">
      <header className="topbar">
        <div>
          <h1>AI Traffic Monitoring</h1>
          <p>Real-Time Vehicle Analytics Dashboard</p>
        </div>
        <span className="status">{status}</span>
      </header>

      <main>
        <h2>Dashboard Overview</h2>

        <section className="stats">
          <div className="stat-card">
            <p>Total Detections</p>
            <h2>{data.total_detections}</h2>
          </div>

          <div className="stat-card">
            <p>Recent Records</p>
            <h2>{data.records.length}</h2>
          </div>

          <div className="stat-card">
            <p>Detected Classes</p>
            <h2>{Object.keys(types).length}</h2>
          </div>

          <div className="stat-card">
            <p>Recorded Colours</p>
            <h2>{Object.keys(colors).length}</h2>
          </div>
        </section>

        <section className="panel live-camera">
          <h3>Live Camera Feed</h3>
          <div className="video-container">
            <iframe
              src="http://localhost:8889/traffic"
              title="Live Traffic Camera"
              allow="autoplay; fullscreen"
              allowFullScreen
            />
          </div>
        </section>

        <section className="analytics">
          <div className="panel">
            <h3>Object Class Metrics</h3>
            {Object.entries(types).length === 0 ? (
              <p>No detection data available.</p>
            ) : (
              Object.entries(types).map(([name, count]) => (
                <div className="metric" key={name}>
                  <span>{name}</span>
                  <strong>{count}</strong>
                </div>
              ))
            )}
          </div>

          <div className="panel">
            <h3>Vehicle Colour Metrics</h3>
            {Object.entries(colors).length === 0 ? (
              <p>No colour data available.</p>
            ) : (
              Object.entries(colors).map(([name, count]) => (
                <div className="metric" key={name}>
                  <span>{name}</span>
                  <strong>{count}</strong>
                </div>
              ))
            )}
          </div>
        </section>

        <section className="panel events">
          <h3>Recent Detection Events</h3>

          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Object</th>
                  <th>Confidence</th>
                  <th>Colour</th>
                  <th>Track ID</th>
                  <th>Camera</th>
                  <th>Detected At</th>
                </tr>
              </thead>

              <tbody>
                {data.records.map((item) => (
                  <tr key={item.id}>
                    <td>{item.id}</td>
                    <td>{item.object_class}</td>
                    <td>{(item.confidence * 100).toFixed(1)}%</td>
                    <td>{item.vehicle_color || 'Unknown'}</td>
                    <td>{item.track_id ?? '-'}</td>
                    <td>{item.camera_id || '-'}</td>
                    <td>
                      {new Date(item.detected_at).toLocaleString()}
                    </td>
                  </tr>
                ))}

                {data.records.length === 0 && (
                  <tr>
                    <td colSpan="7">No detection events found.</td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </section>
      </main>
    </div>
  )
}

export default App















