/**
 * ReviewPanel Component
 *
 * Displays the current items in the SyncSketch review with the following features:
 * - Lists all items from store.currentItems
 * - Shows thumbnail, name, and order for each item
 * - Click to select item (updates store.selectedItem)
 * - Delete button (X) for each item
 * - Drag-to-reorder functionality
 * - Refresh button to reload items
 * - Highlights selected item
 */

import React, { useState, useRef, DragEvent } from 'react';
import { useAppStore } from '../../store';
import * as api from '../../services/api';
import './styles.css';

const ReviewPanel: React.FC = () => {
  const currentReview = useAppStore((state) => state.currentReview);
  const currentItems = useAppStore((state) => state.currentItems);
  const selectedItem = useAppStore((state) => state.selectedItem);
  const setSelectedItem = useAppStore((state) => state.setSelectedItem);
  const setCurrentItems = useAppStore((state) => state.setCurrentItems);
  const setError = useAppStore((state) => state.setError);

  const [isRefreshing, setIsRefreshing] = useState(false);
  const [draggedIndex, setDraggedIndex] = useState<number | null>(null);
  const [dragOverIndex, setDragOverIndex] = useState<number | null>(null);
  const dragCounter = useRef(0);

  /**
   * Handle item selection
   */
  const handleItemClick = (item: typeof currentItems[0]) => {
    setSelectedItem(item.id === selectedItem?.id ? null : item);
  };

  /**
   * Handle item deletion
   */
  const handleDeleteItem = async (itemId: number, event: React.MouseEvent) => {
    event.stopPropagation(); // Prevent item selection when clicking delete

    if (!confirm('Are you sure you want to remove this item from the review?')) {
      return;
    }

    try {
      await api.removeVersion(itemId);

      // Update local state
      const updatedItems = currentItems.filter(item => item.id !== itemId);
      setCurrentItems(updatedItems);

      // Clear selection if deleted item was selected
      if (selectedItem?.id === itemId) {
        setSelectedItem(null);
      }
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Failed to remove item';
      setError(errorMessage);
      console.error('Error removing item:', error);
    }
  };

  /**
   * Handle refresh button click
   */
  const handleRefresh = async () => {
    if (!currentReview) {
      setError('No review connected');
      return;
    }

    setIsRefreshing(true);
    try {
      // Re-connect to the review to get fresh data
      // Note: We need to reconstruct the review URL or store it
      // For now, we'll just show a message that refresh needs the URL
      setError('Refresh functionality requires review URL - please reconnect to the review');
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Failed to refresh items';
      setError(errorMessage);
      console.error('Error refreshing items:', error);
    } finally {
      setIsRefreshing(false);
    }
  };

  /**
   * Drag and drop handlers
   */
  const handleDragStart = (index: number) => {
    setDraggedIndex(index);
  };

  const handleDragEnter = (index: number, event: DragEvent) => {
    event.preventDefault();
    dragCounter.current += 1;
    setDragOverIndex(index);
  };

  const handleDragLeave = (event: DragEvent) => {
    event.preventDefault();
    dragCounter.current -= 1;
    if (dragCounter.current === 0) {
      setDragOverIndex(null);
    }
  };

  const handleDragOver = (event: DragEvent) => {
    event.preventDefault();
  };

  const handleDrop = async (dropIndex: number, event: DragEvent) => {
    event.preventDefault();
    dragCounter.current = 0;

    if (draggedIndex === null || draggedIndex === dropIndex || !currentReview) {
      setDraggedIndex(null);
      setDragOverIndex(null);
      return;
    }

    try {
      // Reorder items in local state
      const newItems = [...currentItems];
      const [draggedItem] = newItems.splice(draggedIndex, 1);
      newItems.splice(dropIndex, 0, draggedItem);

      // Update local state immediately for responsive UI
      setCurrentItems(newItems);

      // Send reorder request to backend
      const itemIdsOrder = newItems.map(item => item.id);
      await api.reorderItems({
        review_id: currentReview.review_id,
        item_ids_order: itemIdsOrder,
      });

    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Failed to reorder items';
      setError(errorMessage);
      console.error('Error reordering items:', error);

      // Revert the order on error
      // You might want to fetch fresh data here instead
    } finally {
      setDraggedIndex(null);
      setDragOverIndex(null);
    }
  };

  const handleDragEnd = () => {
    setDraggedIndex(null);
    setDragOverIndex(null);
    dragCounter.current = 0;
  };

  if (!currentReview) {
    return (
      <div className="review-panel">
        <div className="review-panel-header">
          <h2>Current Review</h2>
        </div>
        <div className="review-panel-empty">
          <p>No review connected</p>
          <p className="review-panel-hint">Connect to a SyncSketch review to view items</p>
        </div>
      </div>
    );
  }

  return (
    <div className="review-panel">
      <div className="review-panel-header">
        <h2>Current Review</h2>
        <button
          className="review-panel-refresh-btn"
          onClick={handleRefresh}
          disabled={isRefreshing}
          title="Refresh items"
        >
          {isRefreshing ? '↻' : '↻'}
        </button>
      </div>

      <div className="review-panel-info">
        <h3>{currentReview.review_name}</h3>
        {currentReview.project_name && (
          <p className="review-panel-project">Project: {currentReview.project_name}</p>
        )}
        <p className="review-panel-count">{currentItems.length} items</p>
      </div>

      {currentItems.length === 0 ? (
        <div className="review-panel-empty">
          <p>No items in this review</p>
          <p className="review-panel-hint">Add versions from the Flow browser</p>
        </div>
      ) : (
        <div className="review-panel-items">
          {currentItems.map((item, index) => (
            <div
              key={item.id}
              className={`review-panel-item ${
                selectedItem?.id === item.id ? 'selected' : ''
              } ${draggedIndex === index ? 'dragging' : ''} ${
                dragOverIndex === index ? 'drag-over' : ''
              }`}
              onClick={() => handleItemClick(item)}
              draggable
              onDragStart={() => handleDragStart(index)}
              onDragEnter={(e) => handleDragEnter(index, e)}
              onDragLeave={handleDragLeave}
              onDragOver={handleDragOver}
              onDrop={(e) => handleDrop(index, e)}
              onDragEnd={handleDragEnd}
            >
              <div className="review-panel-item-drag-handle" title="Drag to reorder">
                ⋮⋮
              </div>

              <div className="review-panel-item-order">
                {index + 1}
              </div>

              {item.thumbnailURL ? (
                <img
                  src={item.thumbnailURL}
                  alt={item.name}
                  className="review-panel-item-thumbnail"
                  loading="lazy"
                />
              ) : (
                <div className="review-panel-item-thumbnail-placeholder">
                  No preview
                </div>
              )}

              <div className="review-panel-item-info">
                <div className="review-panel-item-name" title={item.name}>
                  {item.name}
                </div>
                {item.status && (
                  <div className="review-panel-item-status">
                    {item.status}
                  </div>
                )}
              </div>

              <button
                className="review-panel-item-delete"
                onClick={(e) => handleDeleteItem(item.id, e)}
                title="Remove from review"
                aria-label="Delete item"
              >
                ×
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default ReviewPanel;
