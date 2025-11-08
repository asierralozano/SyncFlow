import React, { useState, useEffect } from 'react';
import { useAppStore } from '../../store';
import * as api from '../../services/api';
import type { FlowProject, SyncSketchReviewInfo } from '../../types';
import './styles.css';

/**
 * ConnectionScreen Component
 *
 * Provides the interface for connecting to a SyncSketch review and selecting a Flow project.
 * This is the initial screen users see before they can work with reviews and versions.
 */
const ConnectionScreen: React.FC = () => {
  // Local state for form inputs
  const [reviewUrl, setReviewUrl] = useState('');
  const [selectedProjectId, setSelectedProjectId] = useState<number | null>(null);
  const [availableProjects, setAvailableProjects] = useState<FlowProject[]>([]);
  const [validationError, setValidationError] = useState<string | null>(null);
  const [connectionStatus, setConnectionStatus] = useState<{
    flow: boolean;
    syncsketch: boolean;
  } | null>(null);

  // Store state and actions
  const {
    isLoading,
    error,
    setLoading,
    setError,
    clearError,
    setCurrentReview,
    setFlowProject,
  } = useAppStore();

  /**
   * Validate SyncSketch review URL format
   */
  const validateUrl = (url: string): boolean => {
    if (!url.trim()) {
      setValidationError('Please enter a SyncSketch review URL');
      return false;
    }

    // Basic URL validation - should contain syncsketch.com
    const urlPattern = /syncsketch\.com/i;
    if (!urlPattern.test(url)) {
      setValidationError('Invalid SyncSketch URL. URL should contain "syncsketch.com"');
      return false;
    }

    setValidationError(null);
    return true;
  };

  /**
   * Fetch connection status on component mount
   */
  useEffect(() => {
    const fetchStatus = async () => {
      try {
        const status = await api.getStatus();
        setConnectionStatus({
          flow: status.flow_connected,
          syncsketch: status.syncsketch_connected,
        });
      } catch (err) {
        console.error('Failed to fetch connection status:', err);
      }
    };

    fetchStatus();
  }, []);

  /**
   * Fetch available Flow projects on component mount
   */
  useEffect(() => {
    const fetchProjects = async () => {
      try {
        const projects = await api.getProjects();
        setAvailableProjects(projects);

        // Auto-select first project if only one exists
        if (projects.length === 1) {
          setSelectedProjectId(projects[0].id);
        }
      } catch (err) {
        console.error('Failed to fetch Flow projects:', err);
        setError('Failed to load Flow projects. Please check your Flow connection.');
      }
    };

    fetchProjects();
  }, [setError]);

  /**
   * Handle connect button click
   */
  const handleConnect = async () => {
    // Clear previous errors
    clearError();
    setValidationError(null);

    // Validate inputs
    if (!validateUrl(reviewUrl)) {
      return;
    }

    if (!selectedProjectId) {
      setValidationError('Please select a Flow project');
      return;
    }

    // Set loading state
    setLoading(true);

    try {
      // Connect to SyncSketch review
      const reviewData = await api.connectToReview(reviewUrl);

      // Create review info object
      const reviewInfo: SyncSketchReviewInfo = {
        review_id: reviewData.review_id,
        review_name: reviewData.review_name,
        project_id: reviewData.project_info?.id || null,
        project_name: reviewData.project_info?.name || null,
      };

      // Find selected Flow project
      const selectedProject = availableProjects.find(
        (p) => p.id === selectedProjectId
      );

      if (!selectedProject) {
        throw new Error('Selected project not found');
      }

      // Update store with successful connection
      setCurrentReview(reviewInfo);
      setFlowProject(selectedProject);

      // Success - the parent component should handle navigation
      console.log('Successfully connected to review:', reviewInfo.review_name);
      console.log('Using Flow project:', selectedProject.name);
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Failed to connect';
      setError(errorMessage);
    } finally {
      setLoading(false);
    }
  };

  /**
   * Handle Enter key press in inputs
   */
  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter') {
      handleConnect();
    }
  };

  return (
    <div className="connection-screen">
      <div className="connection-container">
        <header className="connection-header">
          <h1>SyncFlow</h1>
          <p className="subtitle">Connect your SyncSketch review with Flow Production Tracking</p>
        </header>

        {/* Connection Status Indicators */}
        {connectionStatus && (
          <div className="status-indicators">
            <div className={`status-badge ${connectionStatus.flow ? 'connected' : 'disconnected'}`}>
              <span className="status-dot"></span>
              <span className="status-text">
                Flow {connectionStatus.flow ? 'Connected' : 'Disconnected'}
              </span>
            </div>
            <div className={`status-badge ${connectionStatus.syncsketch ? 'connected' : 'disconnected'}`}>
              <span className="status-dot"></span>
              <span className="status-text">
                SyncSketch {connectionStatus.syncsketch ? 'Connected' : 'Disconnected'}
              </span>
            </div>
          </div>
        )}

        <div className="connection-form">
          {/* SyncSketch Review URL Input */}
          <div className="form-group">
            <label htmlFor="review-url">SyncSketch Review URL</label>
            <input
              id="review-url"
              type="text"
              className="form-input"
              placeholder="https://syncsketch.com/sketch/12345..."
              value={reviewUrl}
              onChange={(e) => setReviewUrl(e.target.value)}
              onKeyPress={handleKeyPress}
              disabled={isLoading}
            />
            <span className="input-hint">
              Enter the full URL of your SyncSketch review
            </span>
          </div>

          {/* Flow Project Dropdown */}
          <div className="form-group">
            <label htmlFor="flow-project">Flow Project</label>
            <select
              id="flow-project"
              className="form-select"
              value={selectedProjectId || ''}
              onChange={(e) => setSelectedProjectId(Number(e.target.value))}
              disabled={isLoading || availableProjects.length === 0}
            >
              <option value="">Select a project...</option>
              {availableProjects.map((project) => (
                <option key={project.id} value={project.id}>
                  {project.name} ({project.code})
                </option>
              ))}
            </select>
            <span className="input-hint">
              {availableProjects.length === 0
                ? 'No projects available. Check Flow connection.'
                : `${availableProjects.length} project${availableProjects.length === 1 ? '' : 's'} available`}
            </span>
          </div>

          {/* Validation Error Display */}
          {validationError && (
            <div className="error-message validation-error">
              <svg className="error-icon" viewBox="0 0 20 20" fill="currentColor">
                <path
                  fillRule="evenodd"
                  d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z"
                  clipRule="evenodd"
                />
              </svg>
              <span>{validationError}</span>
            </div>
          )}

          {/* API Error Display */}
          {error && (
            <div className="error-message api-error">
              <svg className="error-icon" viewBox="0 0 20 20" fill="currentColor">
                <path
                  fillRule="evenodd"
                  d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z"
                  clipRule="evenodd"
                />
              </svg>
              <span>{error}</span>
            </div>
          )}

          {/* Connect Button */}
          <button
            className="connect-button"
            onClick={handleConnect}
            disabled={isLoading || !reviewUrl || !selectedProjectId}
          >
            {isLoading ? (
              <>
                <span className="loading-spinner"></span>
                <span>Connecting...</span>
              </>
            ) : (
              'Connect'
            )}
          </button>
        </div>

        {/* Info Section */}
        <div className="info-section">
          <h3>How to use:</h3>
          <ol>
            <li>Open your SyncSketch review and copy the URL from your browser</li>
            <li>Paste the URL in the field above</li>
            <li>Select the Flow Production Tracking project you want to work with</li>
            <li>Click Connect to start managing your review</li>
          </ol>
        </div>
      </div>
    </div>
  );
};

export default ConnectionScreen;
