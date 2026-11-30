import React, { useState } from 'react';
import { FoodAuthProvider } from '../../context/FoodAuthContext';
import { FoodHeader } from './FoodHeader';
import { FoodSidebar } from './FoodSidebar';

interface FoodLayoutProps {
  children: React.ReactNode;
}

const FoodLayoutInner: React.FC<FoodLayoutProps> = ({ children }) => {
  const [sidebarOpen, setSidebarOpen] = useState(false);

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 flex flex-col font-sans selection:bg-amber-100 selection:text-amber-900">
      {/* 1. Independent Vidyashilp Campus Food Portal Header */}
      <FoodHeader
        onToggleSidebar={() => setSidebarOpen(!sidebarOpen)}
        sidebarOpen={sidebarOpen}
      />

      {/* 2. Body with Sidebar and Main Page Content */}
      <div className="flex-1 flex max-w-7xl w-full mx-auto">
        <FoodSidebar
          isOpen={sidebarOpen}
          onClose={() => setSidebarOpen(false)}
        />

        <main className="flex-1 min-w-0 px-4 sm:px-6 lg:px-8 py-6">
          {children}
        </main>
      </div>

      {/* 3. Footer */}
      <footer className="border-t border-slate-200 bg-white py-6 mt-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-slate-500">
          <div className="flex items-center space-x-2">
            <span className="font-black text-slate-800">Vidyashilp Campus Food Portal</span>
            <span>•</span>
            <span>Founding Campus, Bettenahalli, Bengaluru – 562110</span>
          </div>
          <div className="flex items-center space-x-3 shrink-0">
            <span className="text-[11px] font-bold text-amber-700 bg-amber-50 px-2 py-0.5 rounded-md border border-amber-200/60 whitespace-nowrap">
              Food Microservice v2.0
            </span>
            <span className="whitespace-nowrap">Academic Demonstration System</span>
          </div>
        </div>
      </footer>
    </div>
  );
};

export const FoodLayout: React.FC<FoodLayoutProps> = ({ children }) => {
  return (
    <FoodAuthProvider>
      <FoodLayoutInner>{children}</FoodLayoutInner>
    </FoodAuthProvider>
  );
};
