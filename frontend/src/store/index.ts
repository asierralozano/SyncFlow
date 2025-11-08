import { create } from 'zustand';
import type {
  SyncSketchReviewInfo,
  FlowProject,
  SyncSketchItem,
  QuickAction,
  FlowVersion,
} from '../types';

/**
 * Application state interface
 */
interface AppState {
  // State
  currentReview: SyncSketchReviewInfo | null;
  flowProject: FlowProject | null;
  currentItems: SyncSketchItem[];
  selectedItem: SyncSketchItem | null;
  quickActions: QuickAction[];
  searchResults: FlowVersion[];
  isLoading: boolean;
  error: string | null;

  // Actions
  setCurrentReview: (review: SyncSketchReviewInfo | null) => void;
  setFlowProject: (project: FlowProject | null) => void;
  setCurrentItems: (items: SyncSketchItem[]) => void;
  setSelectedItem: (item: SyncSketchItem | null) => void;
  setQuickActions: (actions: QuickAction[]) => void;
  setSearchResults: (results: FlowVersion[]) => void;
  setLoading: (loading: boolean) => void;
  setError: (error: string | null) => void;
  clearError: () => void;
  reset: () => void;
}

/**
 * Initial state values
 */
const initialState = {
  currentReview: null,
  flowProject: null,
  currentItems: [],
  selectedItem: null,
  quickActions: [],
  searchResults: [],
  isLoading: false,
  error: null,
};

/**
 * Zustand store for managing application state
 *
 * @example
 * ```tsx
 * import { useAppStore } from './store';
 *
 * function MyComponent() {
 *   const currentReview = useAppStore((state) => state.currentReview);
 *   const setCurrentReview = useAppStore((state) => state.setCurrentReview);
 *
 *   // Use the state and actions
 * }
 * ```
 */
export const useAppStore = create<AppState>((set) => ({
  ...initialState,

  /**
   * Set the current SyncSketch review
   * @param review - The review to set, or null to clear
   */
  setCurrentReview: (review) => set({ currentReview: review }),

  /**
   * Set the Flow project
   * @param project - The project to set, or null to clear
   */
  setFlowProject: (project) => set({ flowProject: project }),

  /**
   * Set the current items from SyncSketch
   * @param items - Array of SyncSketch items
   */
  setCurrentItems: (items) => set({ currentItems: items }),

  /**
   * Set the currently selected item
   * @param item - The item to select, or null to clear selection
   */
  setSelectedItem: (item) => set({ selectedItem: item }),

  /**
   * Set the available quick actions
   * @param actions - Array of quick actions
   */
  setQuickActions: (actions) => set({ quickActions: actions }),

  /**
   * Set the search results from Flow
   * @param results - Array of Flow versions matching the search
   */
  setSearchResults: (results) => set({ searchResults: results }),

  /**
   * Set the loading state
   * @param loading - Whether the application is in a loading state
   */
  setLoading: (loading) => set({ isLoading: loading }),

  /**
   * Set an error message
   * @param error - The error message, or null to clear
   */
  setError: (error) => set({ error }),

  /**
   * Clear the current error
   */
  clearError: () => set({ error: null }),

  /**
   * Reset the store to its initial state
   */
  reset: () => set(initialState),
}));
