import { useAppStore } from './store';
import ConnectionScreen from './components/ConnectionScreen';
import Dashboard from './components/Dashboard';
import './App.css';

function App() {
  const { currentReview, error, clearError } = useAppStore();

  return (
    <div className="app">
      <header className="app-header">
        <h1>SyncFlow</h1>
        <p>Flow Production Tracking + SyncSketch Integration</p>
        {currentReview && (
          <div className="app-header-info">
            <span className="review-badge">
              Connected to: {currentReview.review_name}
            </span>
            <button
              className="disconnect-btn"
              onClick={() => window.location.reload()}
              title="Disconnect and reload"
            >
              Disconnect
            </button>
          </div>
        )}
      </header>

      {error && (
        <div className="app-error-banner">
          <span>{error}</span>
          <button onClick={clearError}>&times;</button>
        </div>
      )}

      <main className="app-main">
        {currentReview ? (
          <Dashboard />
        ) : (
          <div className="container">
            <ConnectionScreen />
          </div>
        )}
      </main>
    </div>
  );
}

export default App;
