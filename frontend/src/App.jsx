import React, { useState } from 'react';
import { AuthProvider, useAuth } from './context/AuthContext';
import ProtectedRoute from './components/ProtectedRoute';
import Navbar from './components/Navbar';
import Login from './pages/Login';
import Register from './pages/Register';
import Dashboard from './pages/Dashboard';
import AdminDashboard from './pages/AdminDashboard';
import ResumeAnalyzer from './pages/ResumeAnalyzer';
import CareerPredictor from './pages/CareerPredictor';
import RoadmapDetails from './pages/RoadmapDetails';
import InterviewCoach from './pages/InterviewCoach';
import Chatbot from './pages/Chatbot';

function AppContent() {
  const { user, loading } = useAuth();
  const [activePage, setActivePage] = useState('dashboard');
  const [selectedRole, setSelectedRole] = useState(null);
  const [authView, setAuthView] = useState('login'); // login | register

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

  // Auth Guard
  if (!user) {
    return authView === 'login' ? (
      <Login
        onToggleView={() => setAuthView('register')}
        onLoginSuccess={() => setActivePage('dashboard')}
      />
    ) : (
      <Register
        onToggleView={() => setAuthView('login')}
        onRegisterSuccess={() => setActivePage('dashboard')}
      />
    );
  }

  const renderActivePage = () => {
    switch (activePage) {
      case 'dashboard':
        return (
          <ProtectedRoute>
            <Dashboard 
              setActivePage={setActivePage} 
              setSelectedRole={setSelectedRole} 
            />
          </ProtectedRoute>
        );
      case 'admin-dashboard':
        return (
          <ProtectedRoute requireAdmin={true}>
            <AdminDashboard />
          </ProtectedRoute>
        );
      case 'resume':
        return (
          <ProtectedRoute>
            <ResumeAnalyzer />
          </ProtectedRoute>
        );
      case 'career':
        return (
          <ProtectedRoute>
            <CareerPredictor 
              setActivePage={setActivePage} 
              setSelectedRole={setSelectedRole} 
            />
          </ProtectedRoute>
        );
      case 'roadmap':
        return (
          <ProtectedRoute>
            <RoadmapDetails 
              selectedRole={selectedRole} 
              setActivePage={setActivePage} 
            />
          </ProtectedRoute>
        );
      case 'interview':
        return (
          <ProtectedRoute>
            <InterviewCoach />
          </ProtectedRoute>
        );
      case 'chatbot':
        return (
          <ProtectedRoute>
            <Chatbot />
          </ProtectedRoute>
        );
      default:
        return (
          <ProtectedRoute>
            <Dashboard 
              setActivePage={setActivePage} 
              setSelectedRole={setSelectedRole} 
            />
          </ProtectedRoute>
        );
    }
  };

  return (
    <div className="min-h-screen bg-[#0b0f19] flex flex-col">
      {/* Background glow meshes */}
      <div className="fixed top-[-10%] left-[-10%] w-[50%] h-[50%] bg-indigo-500/5 rounded-full blur-[120px] pointer-events-none"></div>
      <div className="fixed bottom-[-10%] right-[-10%] w-[50%] h-[50%] bg-purple-500/5 rounded-full blur-[120px] pointer-events-none"></div>

      <Navbar activePage={activePage} setActivePage={setActivePage} />
      <main className="flex-1 pb-16 relative z-10">
        {renderActivePage()}
      </main>
    </div>
  );
}

function App() {
  return (
    <AuthProvider>
      <AppContent />
    </AuthProvider>
  );
}

export default App;
