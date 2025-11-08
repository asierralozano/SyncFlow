import { useEffect, useState } from 'react';
import { useAppStore } from '../../store';
import { addVersion } from '../../services/api';
import type { FlowVersion } from '../../types';
import './styles.css';

interface QuickResultsModalProps {
  isOpen: boolean;
  onClose: () => void;
  results: FlowVersion[];
  actionName: string;
}

/**
 * QuickResultsModal Component
 *
 * Displays quick action results in a modal overlay with a grid of versions.
 * Each version can be individually added to the current review, or all can be added at once.
 *
 * Features:
 * - Grid display of versions (thumbnail, name, shot, task, status)
 * - Individual "Add to Review" buttons
 * - "Add All" button to add all results
 * - Close button and backdrop click to close
 * - Escape key to close
 * - Uses Zustand store for current review ID
 * - Calls api.addVersion() to add versions
 */
const QuickResultsModal = ({
  isOpen,
  onClose,
  results,
  actionName,
}: QuickResultsModalProps) => {
  const currentReview = useAppStore((state) => state.currentReview);
  const [addingVersions, setAddingVersions] = useState<Set<number>>(new Set());
  const [addedVersions, setAddedVersions] = useState<Set<number>>(new Set());
  const [isAddingAll, setIsAddingAll] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Handle escape key to close modal
  useEffect(() => {
    const handleEscape = (event: KeyboardEvent) => {
      if (event.key === 'Escape' && isOpen) {
        onClose();
      }
    };

    if (isOpen) {
      document.addEventListener('keydown', handleEscape);
      // Prevent body scroll when modal is open
      document.body.style.overflow = 'hidden';
    }

    return () => {
      document.removeEventListener('keydown', handleEscape);
      document.body.style.overflow = 'unset';
    };
  }, [isOpen, onClose]);

  // Reset state when modal opens/closes
  useEffect(() => {
    if (!isOpen) {
      setAddingVersions(new Set());
      setAddedVersions(new Set());
      setIsAddingAll(false);
      setError(null);
    }
  }, [isOpen]);

  // Handle backdrop click
  const handleBackdropClick = (event: React.MouseEvent<HTMLDivElement>) => {
    if (event.target === event.currentTarget) {
      onClose();
    }
  };

  // Add a single version to the review
  const handleAddVersion = async (version: FlowVersion) => {
    if (!currentReview?.review_id) {
      setError('No review connected. Please connect to a review first.');
      return;
    }

    if (!version.sg_uploaded_movie) {
      setError(`Version "${version.code}" has no video URL.`);
      return;
    }

    setError(null);
    setAddingVersions((prev) => new Set(prev).add(version.id));

    try {
      await addVersion({
        review_id: currentReview.review_id,
        version_id: version.id,
        video_url: version.sg_uploaded_movie,
        metadata: {
          shot: version.entity?.code || '',
          task: version.sg_task?.content || '',
          status: version.sg_status_list || '',
        },
      });

      setAddedVersions((prev) => new Set(prev).add(version.id));
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : `Failed to add version "${version.code}"`
      );
    } finally {
      setAddingVersions((prev) => {
        const newSet = new Set(prev);
        newSet.delete(version.id);
        return newSet;
      });
    }
  };

  // Add all versions to the review
  const handleAddAll = async () => {
    if (!currentReview?.review_id) {
      setError('No review connected. Please connect to a review first.');
      return;
    }

    const versionsToAdd = results.filter(
      (v) => v.sg_uploaded_movie && !addedVersions.has(v.id)
    );

    if (versionsToAdd.length === 0) {
      setError('No versions available to add.');
      return;
    }

    setError(null);
    setIsAddingAll(true);

    let successCount = 0;
    let failCount = 0;

    for (const version of versionsToAdd) {
      try {
        await addVersion({
          review_id: currentReview.review_id,
          version_id: version.id,
          video_url: version.sg_uploaded_movie!,
          metadata: {
            shot: version.entity?.code || '',
            task: version.sg_task?.content || '',
            status: version.sg_status_list || '',
          },
        });

        setAddedVersions((prev) => new Set(prev).add(version.id));
        successCount++;
      } catch (err) {
        failCount++;
        console.error(`Failed to add version ${version.code}:`, err);
      }
    }

    setIsAddingAll(false);

    if (failCount > 0) {
      setError(
        `Added ${successCount} version(s). Failed to add ${failCount} version(s).`
      );
    }
  };

  if (!isOpen) {
    return null;
  }

  return (
    <div className="quick-results-modal-backdrop" onClick={handleBackdropClick}>
      <div className="quick-results-modal">
        <div className="quick-results-modal-header">
          <h2>{actionName}</h2>
          <button
            className="quick-results-modal-close"
            onClick={onClose}
            aria-label="Close modal"
          >
            &times;
          </button>
        </div>

        {error && (
          <div className="quick-results-modal-error">
            {error}
          </div>
        )}

        <div className="quick-results-modal-content">
          {results.length === 0 ? (
            <div className="quick-results-modal-empty">
              No results found for this action.
            </div>
          ) : (
            <>
              <div className="quick-results-modal-toolbar">
                <span className="quick-results-modal-count">
                  {results.length} version{results.length !== 1 ? 's' : ''} found
                </span>
                <button
                  className="quick-results-modal-add-all"
                  onClick={handleAddAll}
                  disabled={
                    isAddingAll ||
                    !currentReview?.review_id ||
                    results.every((v) => addedVersions.has(v.id) || !v.sg_uploaded_movie)
                  }
                >
                  {isAddingAll ? 'Adding All...' : 'Add All'}
                </button>
              </div>

              <div className="quick-results-modal-grid">
                {results.map((version) => {
                  const isAdding = addingVersions.has(version.id);
                  const isAdded = addedVersions.has(version.id);
                  const hasVideo = Boolean(version.sg_uploaded_movie);

                  return (
                    <div key={version.id} className="quick-results-version-card">
                      <div className="quick-results-version-thumbnail">
                        {version.image ? (
                          <img
                            src={version.image}
                            alt={version.code}
                            loading="lazy"
                          />
                        ) : (
                          <div className="quick-results-version-no-image">
                            No Image
                          </div>
                        )}
                      </div>

                      <div className="quick-results-version-info">
                        <div className="quick-results-version-name" title={version.code}>
                          {version.code}
                        </div>

                        <div className="quick-results-version-meta">
                          {version.entity?.code && (
                            <span className="quick-results-version-shot">
                              Shot: {version.entity.code}
                            </span>
                          )}
                          {version.sg_task?.content && (
                            <span className="quick-results-version-task">
                              Task: {version.sg_task.content}
                            </span>
                          )}
                          {version.sg_status_list && (
                            <span
                              className={`quick-results-version-status status-${version.sg_status_list.toLowerCase()}`}
                            >
                              {version.sg_status_list}
                            </span>
                          )}
                        </div>

                        <button
                          className="quick-results-version-add-btn"
                          onClick={() => handleAddVersion(version)}
                          disabled={isAdding || isAdded || !hasVideo || !currentReview?.review_id}
                          title={
                            !hasVideo
                              ? 'No video available'
                              : !currentReview?.review_id
                              ? 'No review connected'
                              : isAdded
                              ? 'Already added'
                              : 'Add to review'
                          }
                        >
                          {isAdding
                            ? 'Adding...'
                            : isAdded
                            ? 'Added'
                            : !hasVideo
                            ? 'No Video'
                            : 'Add to Review'}
                        </button>
                      </div>
                    </div>
                  );
                })}
              </div>
            </>
          )}
        </div>

        <div className="quick-results-modal-footer">
          <button className="quick-results-modal-close-btn" onClick={onClose}>
            Close
          </button>
        </div>
      </div>
    </div>
  );
};

export default QuickResultsModal;
