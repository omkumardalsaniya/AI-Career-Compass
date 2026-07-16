import React from 'react';
import { useAuth } from '../context/AuthContext';

const ProtectedRoute = ({ children, requireAdmin = false }) => {
  const { user, loading } = useAuth();

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-[#0b0f19]">
        <div className="relative w-16 h-16">
          <div className="absolute inset-0 rounded-full border-4 border-indigo-500/20"></div>
          <div className="absolute inset-0 rounded-full border-4 border-indigo-500 border-t-transparent animate-spin"></div>
        </div>
      </div>
    );
  }

  if (!user) {
    // If not authenticated, redirect to landing screen state (handled in App.jsx via page state)
    return <div className="hidden">Redirecting...</div>;
  }

  if (requireAdmin && user.role !== 'admin') {
    return (
      <div className="min-h-screen flex flex-col items-center justify-center bg-[#0b0f19] px-4 text-center">
        <h1 className="text-3xl font-bold text-red-500 mb-2">Access Denied</h1>
        <p className="text-gray-400 max-w-md">You do not have administrative privileges to view this page.</p>
      </div>
    );
  }

  return children;
};

export default ProtectedRoute;
