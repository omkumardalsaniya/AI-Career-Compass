import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import { Award, Compass, Search, RefreshCw, BarChart2, CheckCircle2, ChevronRight, Briefcase } from 'lucide-react';

const CareerPredictor = ({ setActivePage, setSelectedRole }) => {
  const { token } = useAuth();
  const [cgpa, setCgpa] = useState('');
  const [skills, setSkills] = useState('');
  const [interests, setInterests] = useState('');
  const [projects, setProjects] = useState('');
  const [languages, setLanguages] = useState('');

  const [loading, setLoading] = useState(false);
  const [predictions, setPredictions] = useState(null);
  const [error, setError] = useState('');

  const fetchLatestPrediction = async () => {
    try {
      const response = await fetch('/api/career/latest-prediction', {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (response.ok) {
        const data = await response.json();
        setPredictions(data.top_recommendations);
      }
    } catch (err) {
      console.error('Error fetching latest prediction:', err);
    }
  };

  useEffect(() => {
    fetchLatestPrediction();
  }, [token]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    const payload = {
      skills: skills.split(',').map(s => s.trim()).filter(s => s),
      interests: interests.split(',').map(s => s.trim()).filter(s => s),
      cgpa: parseFloat(cgpa) || 8.0,
      projects: projects.split(',').map(s => s.trim()).filter(s => s),
      programming_languages: languages.split(',').map(s => s.trim()).filter(s => s)
    };

    try {
      const response = await fetch('/api/career/predict', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify(payload)
      });

      if (response.ok) {
        const data = await response.json();
        setPredictions(data.top_recommendations);
      } else {
        const err = await response.json();
        setError(err.detail || 'Prediction failed');
      }
    } catch (err) {
      setError('Could not connect to the server');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
      {/* Header */}
      <div>
        <h1 className="text-2xl sm:text-3xl font-extrabold tracking-tight text-white flex items-center gap-3">
          <Award className="text-indigo-500" size={28} /> ML Career Predictor
        </h1>
        <p className="text-gray-400 text-sm mt-1">
          Predict your top career matches using our Random Forest classifier trained on student placement records.
        </p>
      </div>

      {/* Grid: Form (left) vs Predictions list (right) */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        
        {/* Form panel */}
        <div className="lg:col-span-1 glass-panel p-6 sm:p-8 rounded-3xl border border-white/5 space-y-6">
          <h2 className="text-md font-bold text-white flex items-center gap-2">
            Input Profile Details
          </h2>

          {error && (
            <div className="p-4 rounded-xl bg-red-500/10 border border-red-500/20 text-red-400 text-xs">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-xs font-semibold text-gray-400 uppercase tracking-widest mb-1.5">CGPA</label>
              <input
                type="number"
                step="0.01"
                min="0"
                max="10"
                required
                value={cgpa}
                onChange={(e) => setCgpa(e.target.value)}
                placeholder="8.50"
                className="glass-input w-full px-4 py-2 rounded-xl text-sm"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-gray-400 uppercase tracking-widest mb-1.5">Skills (comma-separated)</label>
              <textarea
                rows="2"
                required
                value={skills}
                onChange={(e) => setSkills(e.target.value)}
                placeholder="React, PyTorch, Docker, SQL"
                className="glass-input w-full px-4 py-2 rounded-xl text-sm"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-gray-400 uppercase tracking-widest mb-1.5">Interests (comma-separated)</label>
              <textarea
                rows="2"
                required
                value={interests}
                onChange={(e) => setInterests(e.target.value)}
                placeholder="Artificial Intelligence, Web Development"
                className="glass-input w-full px-4 py-2 rounded-xl text-sm"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-gray-400 uppercase tracking-widest mb-1.5">Projects (comma-separated)</label>
              <textarea
                rows="2"
                required
                value={projects}
                onChange={(e) => setProjects(e.target.value)}
                placeholder="E-commerce site, Object Detection Model"
                className="glass-input w-full px-4 py-2 rounded-xl text-sm"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-gray-400 uppercase tracking-widest mb-1.5">Programming Languages</label>
              <input
                type="text"
                required
                value={languages}
                onChange={(e) => setLanguages(e.target.value)}
                placeholder="Python, JavaScript, Go"
                className="glass-input w-full px-4 py-2 rounded-xl text-sm"
              />
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full flex items-center justify-center gap-2 py-3 px-4 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white font-semibold text-sm transition-all shadow-lg shadow-indigo-600/20 disabled:opacity-50 disabled:cursor-not-allowed cursor-pointer"
            >
              {loading ? (
                <div className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
              ) : (
                <>
                  <BarChart2 size={16} />
                  <span>Run ML Predictor</span>
                </>
              )}
            </button>
          </form>
        </div>

        {/* Predictions panel */}
        <div className="lg:col-span-2">
          {predictions && predictions.length > 0 ? (
            <div className="glass-panel p-6 sm:p-8 rounded-3xl border border-white/5 space-y-6">
              <div>
                <h2 className="text-lg font-bold text-white">Recommended Roles</h2>
                <p className="text-xs text-gray-500 mt-1">Select a role to generate your custom preparation roadmap.</p>
              </div>

              <div className="space-y-4">
                {predictions.map((rec, idx) => (
                  <div
                    key={idx}
                    className="p-5 rounded-2xl bg-white/2 hover:bg-white/4 border border-white/5 hover:border-white/10 transition-all flex flex-col md:flex-row md:items-center justify-between gap-4"
                  >
                    <div className="space-y-2 w-full md:w-3/5">
                      <div className="flex items-center gap-2">
                        <Briefcase size={16} className="text-indigo-400" />
                        <span className="font-bold text-white">{rec.role}</span>
                      </div>
                      <div className="flex items-center gap-4">
                        <span className="text-xs text-gray-400">{Math.round(rec.confidence)}% Match Probability</span>
                      </div>
                      <div className="w-full bg-white/5 rounded-full h-1.5 overflow-hidden">
                        <div
                          className="bg-gradient-to-r from-indigo-500 to-purple-500 h-full rounded-full"
                          style={{ width: `${rec.confidence}%` }}
                        ></div>
                      </div>
                    </div>

                    <button
                      onClick={() => {
                        setSelectedRole(rec.role);
                        setActivePage('roadmap');
                      }}
                      className="flex items-center justify-center gap-1.5 px-4 py-2.5 rounded-xl bg-indigo-600/20 text-indigo-400 hover:bg-indigo-600/30 border border-indigo-500/10 font-semibold text-xs transition-colors cursor-pointer group"
                    >
                      <span>Prepare Roadmap</span>
                      <ChevronRight size={14} className="group-hover:translate-x-0.5 transition-transform" />
                    </button>
                  </div>
                ))}
              </div>
            </div>
          ) : (
            <div className="flex flex-col items-center justify-center p-12 glass-panel rounded-3xl border border-white/5 min-h-[450px] text-center">
              <Award size={48} className="text-gray-600 mb-4 animate-pulse" />
              <h3 className="text-lg font-bold text-white mb-2">Awaiting Predictor Execution</h3>
              <p className="text-sm text-gray-400 max-w-sm">
                Provide your academic record, programming skills, and project summaries in the input form to calculate your career paths.
              </p>
            </div>
          )}
        </div>

      </div>

    </div>
  );
};

export default CareerPredictor;
