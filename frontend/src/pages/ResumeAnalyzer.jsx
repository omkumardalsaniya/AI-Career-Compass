import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import { Upload, FileText, CheckCircle2, AlertCircle, RefreshCw, Star, Info } from 'lucide-react';

const ResumeAnalyzer = () => {
  const { token } = useAuth();
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [analysis, setAnalysis] = useState(null);
  const [history, setHistory] = useState([]);
  const [error, setError] = useState('');
  const [initialLoading, setInitialLoading] = useState(true);

  const fetchLatestAndHistory = async () => {
    setInitialLoading(true);
    try {
      // 1. Fetch latest analysis
      const latestRes = await fetch('/api/resume/latest', {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (latestRes.ok) {
        const data = await latestRes.json();
        setAnalysis(data);
      }

      // 2. Fetch history
      const historyRes = await fetch('/api/resume/history', {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (historyRes.ok) {
        const data = await historyRes.json();
        setHistory(data);
      }
    } catch (err) {
      console.error('Error fetching resume stats:', err);
    } finally {
      setInitialLoading(false);
    }
  };

  useEffect(() => {
    fetchLatestAndHistory();
  }, [token]);

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      const selectedFile = e.target.files[0];
      if (!selectedFile.name.toLowerCase().endsWith('.pdf')) {
        setError('Only PDF resumes are supported. Please select a .pdf file.');
        return;
      }
      setFile(selectedFile);
      setError('');
    }
  };

  const handleDragOver = (e) => e.preventDefault();

  const handleDrop = (e) => {
    e.preventDefault();
    const droppedFile = e.dataTransfer.files[0];
    if (!droppedFile) return;
    if (!droppedFile.name.toLowerCase().endsWith('.pdf')) {
      setError('Only PDF resumes are supported. Please drop a .pdf file.');
      return;
    }
    setFile(droppedFile);
    setError('');
  };

  const handleUpload = async (e) => {
    e.preventDefault();
    if (!file) return;

    setLoading(true);
    setError('');

    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await fetch('/api/resume/analyze', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`
        },
        body: formData
      });

      if (response.ok) {
        const data = await response.json();
        setAnalysis(data);
        setFile(null);
        // Refresh history
        fetchLatestAndHistory();
      } else {
        const err = await response.json();
        setError(err.detail || 'Resume analysis failed');
      }
    } catch (err) {
      setError('Could not connect to the server');
    } finally {
      setLoading(false);
    }
  };

  if (initialLoading) {
    return (
      <div className="flex items-center justify-center min-h-[70vh]">
        <div className="relative w-12 h-12">
          <div className="absolute inset-0 rounded-full border-4 border-indigo-500/20"></div>
          <div className="absolute inset-0 rounded-full border-4 border-indigo-500 border-t-transparent animate-spin"></div>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
      {/* Header */}
      <div>
        <h1 className="text-2xl sm:text-3xl font-extrabold tracking-tight text-white flex items-center gap-3">
          <FileText className="text-indigo-500" size={28} /> AI Resume Analyzer
        </h1>
        <p className="text-gray-400 text-sm mt-1">
          Upload your PDF resume to receive instant ATS scoring, parsed skills, and feedback metrics.
        </p>
      </div>

      {/* Grid: Uploader (left/top) + Analysis Results (right/bottom) */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        
        {/* Uploader Column */}
        <div className="lg:col-span-1 space-y-8">
          
          <div className="glass-panel p-6 sm:p-8 rounded-3xl border border-white/5 space-y-6">
            <h2 className="text-md font-bold text-white">Upload Resume</h2>
            
            {error && (
              <div className="p-4 rounded-xl bg-red-500/10 border border-red-500/20 text-red-400 text-xs">
                {error}
              </div>
            )}

            <form onSubmit={handleUpload} className="space-y-4">
              <label
                className="border-2 border-dashed border-white/10 hover:border-indigo-500/30 rounded-2xl p-8 flex flex-col items-center justify-center gap-3 cursor-pointer transition-colors relative min-h-[160px] bg-white/1"
                onDragOver={handleDragOver}
                onDrop={handleDrop}
              >
                <input
                  type="file"
                  accept=".pdf"
                  onChange={handleFileChange}
                  className="absolute inset-0 opacity-0 cursor-pointer"
                />
                <Upload size={32} className={file ? 'text-emerald-400' : 'text-indigo-400'} />
                <div className="text-center">
                  <span className="text-sm font-semibold text-gray-300 block">
                    {file ? `✓ ${file.name}` : 'Select or Drop PDF File'}
                  </span>
                  <span className="text-[10px] text-gray-500 block mt-1">
                    Max size 5MB · PDF only · Drag &amp; drop supported
                  </span>
                </div>
              </label>

              <button
                type="submit"
                disabled={!file || loading}
                className="w-full flex items-center justify-center gap-2 py-3 px-4 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white font-semibold text-sm transition-all shadow-lg shadow-indigo-600/20 disabled:opacity-50 disabled:cursor-not-allowed cursor-pointer"
              >
                {loading ? (
                  <div className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                ) : (
                  <>
                    <Upload size={16} />
                    <span>Upload & Analyze</span>
                  </>
                )}
              </button>
            </form>
          </div>

          {/* History */}
          <div className="glass-panel p-6 rounded-3xl border border-white/5 space-y-4">
            <h3 className="text-sm font-bold text-white">Upload History</h3>
            {history.length > 0 ? (
              <div className="space-y-3">
                {history.map((h, idx) => (
                  <div
                    key={idx}
                    onClick={() => setAnalysis(h)}
                    className={`p-3 rounded-xl border transition-all cursor-pointer flex items-center justify-between ${
                      analysis?.id === h.id
                        ? 'bg-indigo-600/10 border-indigo-500/20 text-indigo-400'
                        : 'bg-white/2 border-white/5 text-gray-400 hover:text-gray-200'
                    }`}
                  >
                    <div className="truncate w-3/4">
                      <span className="text-xs font-semibold block truncate">{h.file_name}</span>
                      <span className="text-[9px] text-gray-500 block mt-0.5">
                        {new Date(h.uploaded_at).toLocaleDateString()}
                      </span>
                    </div>
                    <span className="text-xs font-bold">{Math.round(h.ats_score)}%</span>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-xs text-gray-500 italic">No history available.</p>
            )}
          </div>

        </div>

        {/* Results Column */}
        <div className="lg:col-span-2">
          {analysis ? (
            <div className="space-y-8">
              
              {/* Score card */}
              <div className="glass-panel p-6 sm:p-8 rounded-3xl border border-white/5 flex flex-col md:flex-row items-center gap-6 sm:gap-8">
                <div className="relative w-28 h-28 flex items-center justify-center flex-shrink-0">
                  <svg className="w-full h-full transform -rotate-90" viewBox="0 0 100 100">
                    <circle
                      cx="50"
                      cy="50"
                      r="42"
                      stroke="rgba(255,255,255,0.03)"
                      strokeWidth="6"
                      fill="transparent"
                    />
                    <circle
                      cx="50"
                      cy="50"
                      r="42"
                      stroke={analysis.ats_score >= 70 ? '#34d399' : '#fbbf24'}
                      strokeWidth="6"
                      fill="transparent"
                      strokeDasharray="263.89"
                      strokeDashoffset={263.89 - (263.89 * analysis.ats_score) / 100}
                      strokeLinecap="round"
                    />
                  </svg>
                  <div className="absolute inset-0 flex flex-col items-center justify-center">
                    <span className="text-2xl font-extrabold text-white">{Math.round(analysis.ats_score)}%</span>
                  </div>
                </div>

                <div className="space-y-2 text-center md:text-left">
                  <h3 className="text-lg font-bold text-white">{analysis.file_name}</h3>
                  <p className="text-xs text-gray-400">
                    Parsed on {new Date(analysis.uploaded_at).toLocaleString()}
                  </p>
                  <span className={`inline-flex px-2.5 py-0.5 rounded-full text-[10px] font-semibold tracking-wider border uppercase ${
                    analysis.ats_score >= 70 
                      ? 'text-emerald-400 border-emerald-500/20 bg-emerald-500/5' 
                      : 'text-amber-400 border-amber-500/20 bg-amber-500/5'
                  }`}>
                    {analysis.ats_score >= 70 ? 'Industry Standard' : 'Requires Re-formatting'}
                  </span>
                </div>
              </div>

              {/* Skills parsed */}
              <div className="glass-panel p-6 sm:p-8 rounded-3xl border border-white/5 space-y-4">
                <h3 className="text-md font-bold text-white flex items-center gap-2">
                  <CheckCircle2 size={16} className="text-indigo-400" /> Extracted Hard Skills
                </h3>
                {analysis.parsed_skills && analysis.parsed_skills.length > 0 ? (
                  <div className="flex flex-wrap gap-2">
                    {analysis.parsed_skills.map((skill, idx) => (
                      <span key={idx} className="px-2.5 py-1 rounded-lg bg-indigo-500/10 border border-indigo-500/10 text-indigo-300 text-xs font-semibold">
                        {skill}
                      </span>
                    ))}
                  </div>
                ) : (
                  <p className="text-xs text-gray-500 italic">No skills extracted. Make sure your resume is formatted clearly.</p>
                )}
              </div>

              {/* ATS feedback suggestions */}
              {analysis.suggestions && (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                  {/* Strengths */}
                  <div className="glass-panel p-6 rounded-3xl border border-white/5 space-y-4">
                    <h4 className="text-sm font-bold text-emerald-400 flex items-center gap-1.5">
                      <Star size={14} /> Strong Sections
                    </h4>
                    <ul className="space-y-2.5 text-xs text-gray-300">
                      {(analysis.suggestions.strong_sections || []).map((item, idx) => (
                        <li key={idx} className="flex gap-2 items-start bg-white/2 p-2.5 rounded-lg border border-white/3">
                          <span className="w-1.5 h-1.5 bg-emerald-400 rounded-full mt-1.5 flex-shrink-0"></span>
                          <span>{item}</span>
                        </li>
                      ))}
                      {(!analysis.suggestions.strong_sections || analysis.suggestions.strong_sections.length === 0) && (
                        <li className="text-gray-500 italic">No strengths data available.</li>
                      )}
                    </ul>
                  </div>

                  {/* Weaknesses */}
                  <div className="glass-panel p-6 rounded-3xl border border-white/5 space-y-4">
                    <h4 className="text-sm font-bold text-amber-400 flex items-center gap-1.5">
                      <Info size={14} /> Actionable Fixes
                    </h4>
                    <ul className="space-y-2.5 text-xs text-gray-300">
                      {(analysis.suggestions.weak_sections || []).map((item, idx) => (
                        <li key={idx} className="flex gap-2 items-start bg-white/2 p-2.5 rounded-lg border border-white/3">
                          <span className="w-1.5 h-1.5 bg-amber-400 rounded-full mt-1.5 flex-shrink-0"></span>
                          <span>{item}</span>
                        </li>
                      ))}
                      {(!analysis.suggestions.weak_sections || analysis.suggestions.weak_sections.length === 0) && (
                        <li className="text-gray-500 italic">No improvement areas found.</li>
                      )}
                    </ul>
                  </div>
                </div>
              )}

              {/* Improvement tips from suggestions object */}
              {analysis.suggestions && (analysis.suggestions.formatting || analysis.suggestions.projects || analysis.suggestions.skills) && (
                <div className="glass-panel p-6 rounded-3xl border border-white/5 space-y-4">
                  <h4 className="text-sm font-bold text-indigo-400 flex items-center gap-1.5">
                    <RefreshCw size={14} /> Detailed Improvement Tips
                  </h4>
                  <div className="space-y-3">
                    {analysis.suggestions.formatting && (
                      <div className="bg-white/2 p-3 rounded-xl border border-white/3">
                        <span className="text-[10px] font-bold uppercase tracking-wider text-gray-500 block mb-1">Formatting</span>
                        <p className="text-xs text-gray-300">{analysis.suggestions.formatting}</p>
                      </div>
                    )}
                    {analysis.suggestions.projects && (
                      <div className="bg-white/2 p-3 rounded-xl border border-white/3">
                        <span className="text-[10px] font-bold uppercase tracking-wider text-gray-500 block mb-1">Projects</span>
                        <p className="text-xs text-gray-300">{analysis.suggestions.projects}</p>
                      </div>
                    )}
                    {analysis.suggestions.skills && (
                      <div className="bg-white/2 p-3 rounded-xl border border-white/3">
                        <span className="text-[10px] font-bold uppercase tracking-wider text-gray-500 block mb-1">Skills to Add</span>
                        <p className="text-xs text-gray-300">{analysis.suggestions.skills}</p>
                      </div>
                    )}
                  </div>
                </div>
              )}

            </div>
          ) : (
            <div className="flex flex-col items-center justify-center p-12 glass-panel rounded-3xl border border-white/5 min-h-[400px] text-center">
              <FileText size={48} className="text-gray-600 mb-4 animate-pulse" />
              <h3 className="text-lg font-bold text-white mb-2">No Resume Analyzed Yet</h3>
              <p className="text-sm text-gray-400 max-w-sm">
                Upload your PDF resume on the left panel to trigger the NLP parser and get immediate ATS feedback.
              </p>
            </div>
          )}
        </div>

      </div>

    </div>
  );
};

export default ResumeAnalyzer;
