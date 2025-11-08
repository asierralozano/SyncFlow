/**
 * QuickActionsPanel Component
 *
 * Displays a grid of quick action buttons that execute predefined queries
 * against Flow Production Tracking. Buttons are disabled when no item is selected.
 */

import { useEffect, useState } from 'react';
import { useAppStore } from '../../store';
import * as api from '../../services/api';
import type { QuickActionExecuteResponse } from '../../types';
import './styles.css';

interface QuickActionsPanelProps {
  /**
   * Callback to open results modal with action results
   */
  onOpenResults: (results: QuickActionExecuteResponse) => void;
}

/**
 * QuickActionsPanel Component
 *
 * Displays quick action buttons that allow users to execute predefined queries
 * based on the currently selected SyncSketch item.
 *
 * @param props - Component props
 * @param props.onOpenResults - Callback function to open results modal
 *
 * @example
 * ```tsx
 * <QuickActionsPanel onOpenResults={(results) => setModalData(results)} />
 * ```
 */
const QuickActionsPanel: React.FC<QuickActionsPanelProps> = ({ onOpenResults }) => {
  const quickActions = useAppStore((state) => state.quickActions);
  const setQuickActions = useAppStore((state) => state.setQuickActions);
  const selectedItem = useAppStore((state) => state.selectedItem);
  const flowProject = useAppStore((state) => state.flowProject);
  const setError = useAppStore((state) => state.setError);

  const [loadingAction, setLoadingAction] = useState<string | null>(null);
  const [loadingInitial, setLoadingInitial] = useState(true);

  /**
   * Load quick actions from the API on component mount
   */
  useEffect(() => {
    const loadQuickActions = async () => {
      try {
        setLoadingInitial(true);
        const actions = await api.getQuickActions();
        setQuickActions(actions);
      } catch (error) {
        const message = error instanceof Error ? error.message : 'Failed to load quick actions';
        setError(message);
        console.error('Error loading quick actions:', error);
      } finally {
        setLoadingInitial(false);
      }
    };

    loadQuickActions();
  }, [setQuickActions, setError]);

  /**
   * Execute a quick action
   */
  const handleActionClick = async (actionName: string) => {
    // Validate required data
    if (!selectedItem) {
      setError('No item selected');
      return;
    }

    if (!flowProject) {
      setError('No Flow project selected');
      return;
    }

    try {
      setLoadingAction(actionName);

      // Execute the quick action
      const result = await api.executeQuickAction({
        action_name: actionName,
        selected_item: selectedItem as any,
        project_id: flowProject.id,
      });

      // Open results modal
      onOpenResults(result);
    } catch (error) {
      const message = error instanceof Error ? error.message : 'Failed to execute quick action';
      setError(message);
      console.error('Error executing quick action:', error);
    } finally {
      setLoadingAction(null);
    }
  };

  /**
   * Determine if action buttons should be disabled
   */
  const isDisabled = !selectedItem || !flowProject;

  return (
    <div className="quick-actions-panel">
      <div className="quick-actions-header">
        <h2>Quick Actions</h2>
        {isDisabled && (
          <p className="quick-actions-help">
            Select an item from the Review Panel to enable quick actions
          </p>
        )}
      </div>

      {loadingInitial ? (
        <div className="quick-actions-loading">
          <p>Loading quick actions...</p>
        </div>
      ) : quickActions.length === 0 ? (
        <div className="quick-actions-empty">
          <p>No quick actions available</p>
        </div>
      ) : (
        <div className="quick-actions-grid">
          {quickActions.map((action) => (
            <button
              key={action.name}
              className={`quick-action-button ${isDisabled ? 'disabled' : ''} ${
                loadingAction === action.name ? 'loading' : ''
              }`}
              onClick={() => handleActionClick(action.name)}
              disabled={isDisabled || loadingAction !== null}
              title={action.description}
            >
              {action.icon && (
                <span className="quick-action-icon">{action.icon}</span>
              )}
              <span className="quick-action-name">{action.name}</span>
              {loadingAction === action.name && (
                <span className="quick-action-spinner">...</span>
              )}
            </button>
          ))}
        </div>
      )}
    </div>
  );
};

export default QuickActionsPanel;
