import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import { Users, FileText, Terminal, Percent, Award, RefreshCw, BarChart3, TrendingUp, Zap } from 'lucide-react';

const AdminDashboard = () => {
  const { token } = useAuth();
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchAdminStats = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await fetch('/api/dashboard/admin/stats', {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });
      if (response.ok) {
        const data = await response.json();
        setStats(data);
      } else {
        const err = await response.json();
        setError(err.detail || 'Failed to fetch admin statistics');
      }
    } catch (err) {
      setError('Could not connect to the server');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchAdminStats();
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
        <h2 className="text-xl font-bold text-red-400 mb-2">Error Loading Admin Statistics</h2>
        <p className="text-gray-400 text-sm mb-6">{error}</p>
        <button
          onClick={fetchAdminStats}
          className="flex items-center gap-2 px-4 py-2 bg-indigo-600 hover:bg-indigo-500 rounded-xl text-white font-semibold text-sm mx-auto transition-colors cursor-pointer"
        >
          <RefreshCw size={16} /> Retry
        </button>
      </div>
    );
  }

  const {
    total_students,
    total_resumes_uploaded,
    total_mock_interviews,
    average_cgpa,
    average_ats_score,
    popular_skills,
    career_recommendations_distribution
  } = stats;

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold tracking-tight text-white flex items-center gap-3">
            <BarChart3 className="text-indigo-500" size={28} /> Admin Insights Panel
          </h1>
          <p className="text-gray-400 text-sm mt-1">
            Real-time analytics and skill distributions across the student corpus.
          </p>
        </div>
        <button
          onClick={fetchAdminStats}
          className="flex items-center gap-2 px-3 py-2 bg-white/5 hover:bg-white/10 text-gray-200 border border-white/10 rounded-xl text-xs font-semibold transition-all cursor-pointer"
        >
          <RefreshCw size={14} /> Refresh
        </button>
      </div>

      {/* Main KPI Stats Row */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-6">
        {/* Card 1 */}
        <div className="glass-panel p-5 rounded-2xl border border-white/5 space-y-3 relative overflow-hidden group">
          <div className="absolute top-0 right-0 p-4 opacity-5 text-indigo-400 group-hover:scale-110 transition-transform">
            <Users size={72} />
          </div>
          <span className="text-xs font-semibold uppercase tracking-wider text-gray-400 block">Total Students</span>
          <span className="text-3xl font-extrabold text-white block">{total_students}</span>
          <span className="text-[10px] text-emerald-400 flex items-center gap-1"><TrendingUp size={10} /> Active placement cycle</span>
        </div>

        {/* Card 2 */}
        <div className="glass-panel p-5 rounded-2xl border border-white/5 space-y-3 relative overflow-hidden group">
          <div className="absolute top-0 right-0 p-4 opacity-5 text-indigo-400 group-hover:scale-110 transition-transform">
            <FileText size={72} />
          </div>
          <span className="text-xs font-semibold uppercase tracking-wider text-gray-400 block">Resumes Evaluated</span>
          <span className="text-3xl font-extrabold text-white block">{total_resumes_uploaded}</span>
          <span className="text-[10px] text-gray-500">PDF documents parsed</span>
        </div>

        {/* Card 3 */}
        <div className="glass-panel p-5 rounded-2xl border border-white/5 space-y-3 relative overflow-hidden group">
          <div className="absolute top-0 right-0 p-4 opacity-5 text-indigo-400 group-hover:scale-110 transition-transform">
            <Terminal size={72} />
          </div>
          <span className="text-xs font-semibold uppercase tracking-wider text-gray-400 block">Mock Interviews</span>
          <span className="text-3xl font-extrabold text-white block">{total_mock_interviews}</span>
          <span className="text-[10px] text-indigo-400 flex items-center gap-0.5"><Zap size={10} /> AI evaluations completed</span>
        </div>

        {/* Card 4 */}
        <div className="glass-panel p-5 rounded-2xl border border-white/5 space-y-3 relative overflow-hidden group">
          <div className="absolute top-0 right-0 p-4 opacity-5 text-indigo-400 group-hover:scale-110 transition-transform">
            <Percent size={72} />
          </div>
          <span className="text-xs font-semibold uppercase tracking-wider text-gray-400 block">Average CGPA</span>
          <span className="text-3xl font-extrabold text-indigo-400 block">{average_cgpa}</span>
          <span className="text-[10px] text-gray-500">Out of 10.0 scale</span>
        </div>

        {/* Card 5 */}
        <div className="glass-panel p-5 rounded-2xl border border-white/5 space-y-3 relative overflow-hidden group">
          <div className="absolute top-0 right-0 p-4 opacity-5 text-indigo-400 group-hover:scale-110 transition-transform">
            <Award size={72} />
          </div>
          <span className="text-xs font-semibold uppercase tracking-wider text-gray-400 block">Average ATS Rating</span>
          <span className="text-3xl font-extrabold text-white block">{average_ats_score}%</span>
          <span className="text-[10px] text-indigo-400">Target score is 75%+</span>
        </div>
      </div>

      {/* Grid: Popular Skills & Recommendations distribution */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        
        {/* Popular Skills list */}
        <div className="glass-panel p-6 sm:p-8 rounded-3xl border border-white/5 space-y-6">
          <div>
            <h3 className="text-md font-bold text-white">Top 10 High-Demand Skills</h3>
            <p className="text-xs text-gray-500 mt-1">Identified across all uploaded student resumes.</p>
          </div>
          
          <div className="space-y-4">
            {popular_skills && popular_skills.length > 0 ? (
              popular_skills.map((item, idx) => (
                <div key={idx} className="flex items-center justify-between text-sm">
                  <div className="flex items-center gap-3 w-1/3">
                    <span className="text-xs font-bold text-gray-500">#{idx + 1}</span>
                    <span className="font-semibold text-gray-300">{item.skill}</span>
                  </div>
                  <div className="w-1/2 bg-white/5 rounded-full h-2 overflow-hidden mx-4">
                    <div
                      className="bg-indigo-500 h-full rounded-full"
                      style={{ width: `${(item.count / total_resumes_uploaded) * 100 || 10}%` }}
                    ></div>
                  </div>
                  <span className="text-xs font-semibold text-indigo-400 w-12 text-right">{item.count} students</span>
                </div>
              ))
            ) : (
              <p className="text-sm text-gray-400 italic py-6 text-center">No skills aggregated yet.</p>
            )}
          </div>
        </div>

        {/* Career Recommendations distribution */}
        <div className="glass-panel p-6 sm:p-8 rounded-3xl border border-white/5 space-y-6">
          <div>
            <h3 className="text-md font-bold text-white">Career Choice Distribution</h3>
            <p className="text-xs text-gray-500 mt-1">Aggregated target recommendations mapped by the ML pipeline.</p>
          </div>

          <div className="space-y-4">
            {career_recommendations_distribution && Object.keys(career_recommendations_distribution).length > 0 ? (
              Object.entries(career_recommendations_distribution).map(([role, count], idx) => {
                const totalPredictions = Object.values(career_recommendations_distribution).reduce((a, b) => a + b, 0);
                const percent = Math.round((count / totalPredictions) * 100);
                return (
                  <div key={idx} className="flex items-center justify-between text-sm">
                    <span className="font-semibold text-gray-300 w-2/5 truncate">{role}</span>
                    <div className="w-2/5 bg-white/5 rounded-full h-2 overflow-hidden mx-4">
                      <div
                        className="bg-purple-500 h-full rounded-full"
                        style={{ width: `${percent}%` }}
                      ></div>
                    </div>
                    <span className="text-xs font-semibold text-purple-400 w-16 text-right">{count} ({percent}%)</span>
                  </div>
                );
              })
            ) : (
              <p className="text-sm text-gray-400 italic py-6 text-center">No career choice distributions available.</p>
            )}
          </div>
        </div>

      </div>

    </div>
  );
};

export default AdminDashboard;
