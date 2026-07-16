import React from 'react';
import { useAuth } from '../context/AuthContext';
import { Compass, FileText, Bot, Award, BarChart2, LogOut, Terminal, BookOpen } from 'lucide-react';

const Navbar = ({ activePage, setActivePage }) => {
  const { user, logout } = useAuth();

  if (!user) return null;

  const isAdmin = user.role === 'admin';

  const navItems = isAdmin 
    ? [
        { id: 'admin-dashboard', label: 'Admin Panel', icon: BarChart2 },
        { id: 'dashboard', label: 'My Dashboard', icon: Compass },
        { id: 'resume', label: 'Resume Analyzer', icon: FileText },
        { id: 'career', label: 'Career Recommender', icon: Award },
        { id: 'chatbot', label: 'AI Compass Bot', icon: Bot },
        { id: 'interview', label: 'Interview Coach', icon: Terminal },
      ]
    : [
        { id: 'dashboard', label: 'Dashboard', icon: Compass },
        { id: 'resume', label: 'Resume Analyzer', icon: FileText },
        { id: 'career', label: 'Career Recommender', icon: Award },
        { id: 'chatbot', label: 'AI Compass Bot', icon: Bot },
        { id: 'interview', label: 'Interview Coach', icon: Terminal },
      ];

  return (
    <nav className="sticky top-0 z-50 glass-panel border-b border-white/5 px-6 py-4 flex items-center justify-between">
      {/* Brand logo */}
      <div className="flex items-center gap-3 cursor-pointer" onClick={() => setActivePage('dashboard')}>
        <div className="bg-indigo-600 p-2 rounded-lg text-white shadow-lg shadow-indigo-500/30">
          <Compass size={20} className="animate-spin-slow" />
        </div>
        <div>
          <span className="font-bold text-lg tracking-wide bg-gradient-to-r from-white via-indigo-200 to-indigo-400 bg-clip-text text-transparent">
            AI Career Compass
          </span>
          <span className="block text-[10px] text-indigo-400 font-semibold tracking-widest uppercase">
            Personalized Career Coach
          </span>
        </div>
      </div>

      {/* Nav links */}
      <div className="hidden lg:flex items-center gap-1">
        {navItems.map((item) => {
          const Icon = item.icon;
          const isActive = activePage === item.id || (item.id === 'dashboard' && activePage === 'roadmap');
          return (
            <button
              key={item.id}
              onClick={() => setActivePage(item.id)}
              className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-all ${
                isActive
                  ? 'bg-indigo-600/20 text-indigo-400 border border-indigo-500/20'
                  : 'text-gray-400 hover:text-gray-200 hover:bg-white/5 border border-transparent'
              }`}
            >
              <Icon size={16} />
              {item.label}
            </button>
          );
        })}
      </div>

      {/* User Actions */}
      <div className="flex items-center gap-4">
        <div className="text-right hidden sm:block">
          <span className="block text-sm font-medium text-gray-200">{user.full_name}</span>
          <span className="block text-xs text-indigo-400 uppercase tracking-widest font-semibold">{user.role}</span>
        </div>
        <button
          onClick={logout}
          className="flex items-center gap-2 p-2 sm:px-3 sm:py-2 rounded-lg text-gray-400 hover:text-red-400 hover:bg-red-500/10 border border-transparent hover:border-red-500/20 transition-all text-sm"
          title="Sign Out"
        >
          <LogOut size={16} />
          <span className="hidden sm:inline">Sign Out</span>
        </button>
      </div>
    </nav>
  );
};

export default Navbar;
