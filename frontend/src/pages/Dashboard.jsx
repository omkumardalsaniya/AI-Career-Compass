import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import { ArrowRight, CheckCircle2, AlertTriangle, Play, Award, Compass, FileText, Bot, Terminal, Briefcase, RefreshCw } from 'lucide-react';

const Dashboard = ({ setActivePage, setSelectedRole }) => {
  const { token } = useAuth();
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchStats = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await fetch('/api/dashboard/stats', {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });
      if (response.ok) {
        const data = await response.json();
        setStats(data);
      } else {
        const err = await response.json();
        setError(err.detail || 'Failed to fetch dashboard stats');
      }
    } catch (err) {
      setError('Could not connect to the server');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchStats();
  }, [token]);

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[70vh]">
        <div className="relative w-12 h-12">
          <div className="absolute inset-0 rounded-full border-4 border-indigo-500/20"></div>
          <div className="absolute inset-0 rounded-full border-4 border-indigo-500 border-t-transparent animate-spin"></div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="max-w-xl mx-auto mt-12 p-6 glass-panel rounded-2xl border border-red-500/20 text-center">
        <h2 className="text-xl font-bold text-red-400 mb-2">Error Loading Dashboard</h2>
        <p className="text-gray-400 text-sm mb-6">{error}</p>
        <button
          onClick={fetchStats}
          className="flex items-center gap-2 px-4 py-2 bg-indigo-600 hover:bg-indigo-500 rounded-xl text-white font-semibold text-sm mx-auto transition-colors cursor-pointer"
        >
          <RefreshCw size={16} /> Retry
        </button>
      </div>
    );
  }

  const {
    full_name,
    placement_readiness,
    resume_score,
    latest_career_prediction,
    roadmap,
    strong_areas,
    weak_areas,
    skills_list
  } = stats;

  const score = placement_readiness?.overall_score || 0;
  const tier = placement_readiness?.tier || 'Needs Preparation';
  
  // Dynamic color matching
  const getScoreColor = (val) => {
    if (val >= 80) return 'text-emerald-400 border-emerald-500/20';
    if (val >= 60) return 'text-amber-400 border-amber-500/20';
    return 'text-rose-400 border-rose-500/20';
  };

  const getScoreStroke = (val) => {
    if (val >= 80) return '#34d399'; // Emerald
    if (val >= 60) return '#fbbf24'; // Amber
    return '#f87171'; // Rose
  };

  const strokeDashoffset = 282.7 - (282.7 * score) / 100;

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
      {/* Top Welcome */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 glass-panel p-6 sm:p-8 rounded-3xl border border-white/5 shadow-xl">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold tracking-tight text-white">
            Hello, {full_name}!
          </h1>
          <p className="text-gray-400 text-sm mt-1 sm:mt-2">
            Here is your placement readiness report and AI coaching updates for today.
          </p>
        </div>
        <div className="flex gap-3">
          <button
            onClick={() => setActivePage('resume')}
            className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white font-semibold text-sm transition-all shadow-lg shadow-indigo-600/20 cursor-pointer"
          >
            <FileText size={16} /> Analyze Resume
          </button>
          <button
            onClick={() => setActivePage('interview')}
            className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-white/5 hover:bg-white/10 text-gray-200 hover:text-white border border-white/10 font-semibold text-sm transition-all cursor-pointer"
          >
            <Terminal size={16} /> Practice Mock
          </button>
        </div>
      </div>

      {/* Grid: 3 columns */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        
        {/* Left Column: Gauge and Key Metrics */}
        <div className="lg:col-span-1 glass-panel p-6 sm:p-8 rounded-3xl border border-white/5 flex flex-col items-center justify-between relative min-h-[380px]">
          <div className="w-full">
            <h2 className="text-sm font-semibold tracking-wider uppercase text-gray-400">Placement Readiness</h2>
            <p className="text-xs text-gray-500 mt-1">Weighted metric evaluated across CGPA, Resume, Skills, and Interviews.</p>
          </div>

          {/* SVG Gauge */}
          <div className="relative w-44 h-44 flex items-center justify-center my-6">
            <svg className="w-full h-full transform -rotate-90" viewBox="0 0 100 100">
              <circle
                cx="50"
                cy="50"
                r="45"
                stroke="rgba(255,255,255,0.03)"
                strokeWidth="7"
                fill="transparent"
              />
              <circle
                cx="50"
                cy="50"
                r="45"
                stroke={getScoreStroke(score)}
                strokeWidth="7"
                fill="transparent"
                strokeDasharray="282.7"
                strokeDashoffset={strokeDashoffset}
                strokeLinecap="round"
                className="transition-all duration-1000 ease-out"
              />
            </svg>
            <div className="absolute inset-0 flex flex-col items-center justify-center text-center">
              <span className="text-4xl font-extrabold text-white">{Math.round(score)}</span>
              <span className="text-xs text-gray-500 mt-0.5">out of 100</span>
            </div>
          </div>

          <div className="text-center w-full">
            <span className={`inline-flex px-3 py-1 rounded-full text-xs font-semibold uppercase tracking-wider border ${getScoreColor(score)} bg-white/2`}>
              {tier}
            </span>
          </div>
        </div>

        {/* Middle Column: Career Predictions & Roadmap */}
        <div className="lg:col-span-2 space-y-8">
          
          {/* Top Recommendations */}
          <div className="glass-panel p-6 sm:p-8 rounded-3xl border border-white/5 space-y-6">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-bold text-white flex items-center gap-2">
                <Briefcase size={18} className="text-indigo-400" /> Predicted Career Paths
              </h2>
              <button
                onClick={() => setActivePage('career')}
                className="text-xs font-semibold text-indigo-400 hover:text-indigo-300 flex items-center gap-1 cursor-pointer"
              >
                Configure <ArrowRight size={14} />
              </button>
            </div>

            {latest_career_prediction && latest_career_prediction.length > 0 ? (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {latest_career_prediction.slice(0, 4).map((rec, idx) => (
                  <div
                    key={idx}
                    onClick={() => {
                      setSelectedRole(rec.role);
                      setActivePage('roadmap');
                    }}
                    className="p-4 rounded-2xl bg-white/3 hover:bg-white/5 border border-white/5 hover:border-white/10 transition-all cursor-pointer group"
                  >
                    <div className="flex items-center justify-between mb-2">
                      <span className="font-semibold text-gray-200 group-hover:text-white transition-colors">{rec.role}</span>
                      <span className="text-xs font-semibold text-indigo-400">{Math.round(rec.confidence)}% match</span>
                    </div>
                    <div className="w-full bg-white/5 rounded-full h-1.5 overflow-hidden">
                      <div
                        className="bg-indigo-500 h-full rounded-full transition-all"
                        style={{ width: `${rec.confidence}%` }}
                      ></div>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="p-6 text-center border border-dashed border-white/10 rounded-2xl">
                <p className="text-sm text-gray-400 mb-4">No career predictions run yet.</p>
                <button
                  onClick={() => setActivePage('career')}
                  className="inline-flex items-center gap-2 px-4 py-2 bg-indigo-600/20 text-indigo-400 hover:bg-indigo-600/30 border border-indigo-500/20 rounded-xl text-sm font-semibold transition-all cursor-pointer"
                >
                  <Award size={16} /> Predict Careers Now
                </button>
              </div>
            )}
          </div>

          {/* Active Roadmap Progress */}
          <div className="glass-panel p-6 sm:p-8 rounded-3xl border border-white/5">
            <h2 className="text-lg font-bold text-white flex items-center gap-2 mb-4">
              <Compass size={18} className="text-indigo-400" /> Active Roadmap Tracker
            </h2>

            {roadmap && roadmap.target_role !== "None" ? (
              <div className="space-y-4">
                <div className="flex justify-between items-center text-sm">
                  <div>
                    <span className="text-gray-400">Target Role: </span>
                    <span className="font-semibold text-indigo-400">{roadmap.target_role}</span>
                  </div>
                  <span className="font-semibold text-gray-200">{Math.round(roadmap.progress)}% Complete</span>
                </div>
                <div className="w-full bg-white/5 rounded-full h-2.5 overflow-hidden">
                  <div
                    className="bg-gradient-to-r from-indigo-500 to-purple-500 h-full rounded-full transition-all duration-500"
                    style={{ width: `${roadmap.progress}%` }}
                  ></div>
                </div>
                <div className="flex justify-end">
                  <button
                    onClick={() => {
                      setSelectedRole(roadmap.target_role);
                      setActivePage('roadmap');
                    }}
                    className="inline-flex items-center gap-1 text-xs font-semibold text-indigo-400 hover:text-indigo-300 group cursor-pointer"
                  >
                    View detailed steps <ArrowRight size={14} className="group-hover:translate-x-0.5 transition-transform" />
                  </button>
                </div>
              </div>
            ) : (
              <div className="p-6 text-center border border-dashed border-white/10 rounded-2xl">
                <p className="text-sm text-gray-400 mb-4">You have not started tracking any study roadmap yet.</p>
                <button
                  onClick={() => setActivePage('career')}
                  className="inline-flex items-center gap-2 px-4 py-2 bg-indigo-600/20 text-indigo-400 hover:bg-indigo-600/30 border border-indigo-500/20 rounded-xl text-sm font-semibold transition-all cursor-pointer"
                >
                  Choose Target Role
                </button>
              </div>
            )}
          </div>

        </div>
      </div>

      {/* Grid: Strengths & Weaknesses */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
        
        {/* Strengths */}
        <div className="glass-panel p-6 sm:p-8 rounded-3xl border border-white/5 space-y-4">
          <h3 className="text-md font-bold text-white flex items-center gap-2">
            <CheckCircle2 className="text-emerald-400" size={18} /> Verified Strengths
          </h3>
          <ul className="space-y-3">
            {strong_areas.map((str, i) => (
              <li key={i} className="flex gap-2.5 items-start text-sm text-gray-300 bg-white/2 p-3 rounded-xl border border-white/3">
                <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 mt-2 flex-shrink-0"></span>
                <span>{str}</span>
              </li>
            ))}
          </ul>
        </div>

        {/* Weaknesses */}
        <div className="glass-panel p-6 sm:p-8 rounded-3xl border border-white/5 space-y-4">
          <h3 className="text-md font-bold text-white flex items-center gap-2">
            <AlertTriangle className="text-amber-400" size={18} /> Recommended Focus Areas
          </h3>
          <ul className="space-y-3">
            {weak_areas.map((weak, i) => (
              <li key={i} className="flex gap-2.5 items-start text-sm text-gray-300 bg-white/2 p-3 rounded-xl border border-white/3">
                <span className="w-1.5 h-1.5 rounded-full bg-amber-400 mt-2 flex-shrink-0"></span>
                <span>{weak}</span>
              </li>
            ))}
          </ul>
        </div>

      </div>

      {/* Skills Inventory */}
      <div className="glass-panel p-6 sm:p-8 rounded-3xl border border-white/5 space-y-4">
        <h3 className="text-lg font-bold text-white">Extracted Skills Inventory</h3>
        {skills_list && skills_list.length > 0 ? (
          <div className="flex flex-wrap gap-2.5">
            {skills_list.map((skill, idx) => (
              <span key={idx} className="px-3 py-1.5 rounded-xl bg-indigo-500/10 text-indigo-300 border border-indigo-500/10 text-xs font-medium">
                {skill}
              </span>
            ))}
          </div>
        ) : (
          <p className="text-sm text-gray-400 italic">No skills cataloged yet. Upload a PDF resume to import your skills automatically.</p>
        )}
      </div>

    </div>
  );
};

export default Dashboard;
