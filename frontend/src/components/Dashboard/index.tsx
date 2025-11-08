/**
 * Dashboard Component
 *
 * Main dashboard layout with three panels:
 * - Left: ReviewPanel (current review items)
 * - Center: BrowserPanel (Flow version browser)
 * - Right: QuickActionsPanel (quick action buttons)
 */

import { useState } from 'react';
import ReviewPanel from '../ReviewPanel';
import BrowserPanel from '../BrowserPanel';
import QuickActionsPanel from '../QuickActionsPanel';
import QuickResultsModal from '../QuickResultsModal';
import { QuickActionExecuteResponse } from '../../types';
import './styles.css';

const Dashboard: React.FC = () => {
  const [quickResults, setQuickResults] = useState<QuickActionExecuteResponse | null>(null);
  const [isModalOpen, setIsModalOpen] = useState(false);

  const handleQuickActionResults = (results: QuickActionExecuteResponse) => {
    setQuickResults(results);
    setIsModalOpen(true);
  };

  const handleCloseModal = () => {
    setIsModalOpen(false);
    setQuickResults(null);
  };

  return (
    <div className="dashboard">
      <div className="dashboard-panels">
        {/* Left Panel: Current Review */}
        <div className="dashboard-panel dashboard-panel-left">
          <ReviewPanel />
        </div>

        {/* Center Panel: Flow Version Browser */}
        <div className="dashboard-panel dashboard-panel-center">
          <BrowserPanel />
        </div>

        {/* Right Panel: Quick Actions */}
        <div className="dashboard-panel dashboard-panel-right">
          <QuickActionsPanel onOpenResults={handleQuickActionResults} />
        </div>
      </div>

      {/* Quick Results Modal */}
      {quickResults && (
        <QuickResultsModal
          isOpen={isModalOpen}
          onClose={handleCloseModal}
          results={quickResults.versions}
          actionName={quickResults.action_name}
        />
      )}
    </div>
  );
};

export default Dashboard;
