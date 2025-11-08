import React, { useState } from 'react';
import { useAppStore } from '../../store';
import * as api from '../../services/api';
import type { FlowSearchFilters } from '../../types';
import './styles.css';

/**
 * BrowserPanel Component
 *
 * Allows users to search for versions from Flow Production Tracking and add them
 * to the current SyncSketch review. Features include:
 * - Filter inputs for Pipeline Step/Task, Shot code, Sequence code, and Status
 * - Search functionality that queries the Flow API
 * - Grid display of search results with thumbnails
 * - Add button to add versions to the current review
 * - Pagination support for large result sets
 * - Loading states during API calls
 */
const BrowserPanel: React.FC = () => {
  // Zustand store state
  const searchResults = useAppStore((state) => state.searchResults);
  const setSearchResults = useAppStore((state) => state.setSearchResults);
  const isLoading = useAppStore((state) => state.isLoading);
  const setLoading = useAppStore((state) => state.setLoading);
  const setError = useAppStore((state) => state.setError);
  const currentReview = useAppStore((state) => state.currentReview);
  const flowProject = useAppStore((state) => state.flowProject);

  // Local state for filter inputs
  const [filters, setFilters] = useState<FlowSearchFilters>({
    task: '',
    shot: '',
    sequence: '',
    status: '',
  });

  // Local state for pagination
  const [currentPage, setCurrentPage] = useState(1);
  const [totalCount, setTotalCount] = useState(0);
  const itemsPerPage = 12;

  // Local state for tracking which versions are being added
  const [addingVersionIds, setAddingVersionIds] = useState<Set<number>>(new Set());

  /**
   * Handle filter input changes
   */
  const handleFilterChange = (field: keyof FlowSearchFilters, value: string) => {
    setFilters((prev) => ({
      ...prev,
      [field]: value,
    }));
  };

  /**
   * Handle search button click
   * Calls the API to search for versions with current filters
   */
  const handleSearch = async () => {
    if (!flowProject) {
      setError('No Flow project selected');
      return;
    }

    setLoading(true);
    setError(null);
    setCurrentPage(1);

    try {
      // Build filters object, only including non-empty values
      const searchFilters: FlowSearchFilters = {};
      if (filters.task) searchFilters.task = filters.task;
      if (filters.shot) searchFilters.shot = filters.shot;
      if (filters.sequence) searchFilters.sequence = filters.sequence;
      if (filters.status) searchFilters.status = filters.status;

      const response = await api.searchVersions({
        project_id: flowProject.id,
        filters: searchFilters,
      });

      setSearchResults(response.versions);
      setTotalCount(response.total_count);
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Search failed';
      setError(errorMessage);
      setSearchResults([]);
      setTotalCount(0);
    } finally {
      setLoading(false);
    }
  };

  /**
   * Handle adding a version to the current review
   */
  const handleAddVersion = async (versionId: number, videoUrl: string) => {
    if (!currentReview) {
      setError('No review connected');
      return;
    }

    if (!videoUrl) {
      setError('No video URL available for this version');
      return;
    }

    // Mark this version as being added
    setAddingVersionIds((prev) => new Set(prev).add(versionId));

    try {
      const version = searchResults.find((v) => v.id === versionId);
      const metadata = version ? {
        shot: version.entity?.code,
        task: version.sg_task?.content,
        status: version.sg_status_list,
      } : {};

      await api.addVersion({
        review_id: currentReview.review_id,
        version_id: versionId,
        video_url: videoUrl,
        metadata,
      });

      // Success - could add a toast notification here
      console.log(`Version ${versionId} added to review successfully`);
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Failed to add version';
      setError(errorMessage);
    } finally {
      // Remove from adding set
      setAddingVersionIds((prev) => {
        const newSet = new Set(prev);
        newSet.delete(versionId);
        return newSet;
      });
    }
  };

  /**
   * Handle pagination - go to next page
   */
  const handleNextPage = () => {
    if (currentPage * itemsPerPage < totalCount) {
      setCurrentPage((prev) => prev + 1);
    }
  };

  /**
   * Handle pagination - go to previous page
   */
  const handlePreviousPage = () => {
    if (currentPage > 1) {
      setCurrentPage((prev) => prev - 1);
    }
  };

  /**
   * Get paginated results for current page
   */
  const getPaginatedResults = () => {
    const startIndex = (currentPage - 1) * itemsPerPage;
    const endIndex = startIndex + itemsPerPage;
    return searchResults.slice(startIndex, endIndex);
  };

  const paginatedResults = getPaginatedResults();
  const totalPages = Math.ceil(totalCount / itemsPerPage);

  return (
    <div className="browser-panel">
      <div className="browser-header">
        <h2>Flow Version Browser</h2>
      </div>

      {/* Filter Section */}
      <div className="filter-section">
        <div className="filter-row">
          <div className="filter-group">
            <label htmlFor="task-filter">Pipeline Step / Task</label>
            <input
              id="task-filter"
              type="text"
              placeholder="e.g., FX, Comp, Anim"
              value={filters.task || ''}
              onChange={(e) => handleFilterChange('task', e.target.value)}
              disabled={isLoading}
            />
          </div>

          <div className="filter-group">
            <label htmlFor="shot-filter">Shot Code</label>
            <input
              id="shot-filter"
              type="text"
              placeholder="e.g., SH010"
              value={filters.shot || ''}
              onChange={(e) => handleFilterChange('shot', e.target.value)}
              disabled={isLoading}
            />
          </div>

          <div className="filter-group">
            <label htmlFor="sequence-filter">Sequence Code</label>
            <input
              id="sequence-filter"
              type="text"
              placeholder="e.g., SEQ010"
              value={filters.sequence || ''}
              onChange={(e) => handleFilterChange('sequence', e.target.value)}
              disabled={isLoading}
            />
          </div>

          <div className="filter-group">
            <label htmlFor="status-filter">Status</label>
            <input
              id="status-filter"
              type="text"
              placeholder="e.g., apr, rev, fin"
              value={filters.status || ''}
              onChange={(e) => handleFilterChange('status', e.target.value)}
              disabled={isLoading}
            />
          </div>
        </div>

        <div className="filter-actions">
          <button
            className="search-button"
            onClick={handleSearch}
            disabled={isLoading || !flowProject}
          >
            {isLoading ? 'Searching...' : 'Search'}
          </button>
          {!flowProject && (
            <span className="warning-text">Select a Flow project first</span>
          )}
        </div>
      </div>

      {/* Results Section */}
      <div className="results-section">
        {isLoading && (
          <div className="loading-state">
            <div className="spinner"></div>
            <p>Searching for versions...</p>
          </div>
        )}

        {!isLoading && searchResults.length === 0 && (
          <div className="empty-state">
            <p>No results found. Try adjusting your filters.</p>
          </div>
        )}

        {!isLoading && paginatedResults.length > 0 && (
          <>
            <div className="results-grid">
              {paginatedResults.map((version) => {
                const isAdding = addingVersionIds.has(version.id);
                const hasVideo = !!version.sg_uploaded_movie;

                return (
                  <div key={version.id} className="version-card">
                    <div className="version-thumbnail">
                      {version.image ? (
                        <img src={version.image} alt={version.code} />
                      ) : (
                        <div className="no-thumbnail">No thumbnail</div>
                      )}
                    </div>

                    <div className="version-info">
                      <h3 className="version-name" title={version.code}>
                        {version.code}
                      </h3>

                      <div className="version-details">
                        <div className="detail-row">
                          <span className="detail-label">Shot:</span>
                          <span className="detail-value">
                            {version.entity?.code || 'N/A'}
                          </span>
                        </div>

                        <div className="detail-row">
                          <span className="detail-label">Task:</span>
                          <span className="detail-value">
                            {version.sg_task?.content || 'N/A'}
                          </span>
                        </div>

                        <div className="detail-row">
                          <span className="detail-label">Status:</span>
                          <span className={`status-badge ${version.sg_status_list || 'unknown'}`}>
                            {version.sg_status_list || 'N/A'}
                          </span>
                        </div>
                      </div>

                      <button
                        className="add-button"
                        onClick={() => handleAddVersion(version.id, version.sg_uploaded_movie || '')}
                        disabled={isAdding || !hasVideo || !currentReview}
                        title={
                          !currentReview
                            ? 'Connect to a review first'
                            : !hasVideo
                            ? 'No video available'
                            : 'Add to review'
                        }
                      >
                        {isAdding ? (
                          <span className="button-spinner"></span>
                        ) : (
                          '+'
                        )}
                      </button>
                    </div>
                  </div>
                );
              })}
            </div>

            {/* Pagination */}
            {totalPages > 1 && (
              <div className="pagination">
                <button
                  className="pagination-button"
                  onClick={handlePreviousPage}
                  disabled={currentPage === 1}
                >
                  Previous
                </button>

                <span className="pagination-info">
                  Page {currentPage} of {totalPages} ({totalCount} total results)
                </span>

                <button
                  className="pagination-button"
                  onClick={handleNextPage}
                  disabled={currentPage >= totalPages}
                >
                  Next
                </button>
              </div>
            )}
          </>
        )}
      </div>
    </div>
  );
};

export default BrowserPanel;
