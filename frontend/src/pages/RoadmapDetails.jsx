import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import { Compass, CheckCircle2, ChevronRight, Award, Circle, ArrowLeft, BookOpen, Clock, ListChecks, HelpCircle } from 'lucide-react';

const RoadmapDetails = ({ selectedRole, setActivePage }) => {
  const { token } = useAuth();
  const [skillGap, setSkillGap] = useState(null);
  const [roadmap, setRoadmap] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const fetchRoadmapAndGaps = async () => {
    if (!selectedRole) return;
    setLoading(true);
    setError('');
    try {
      // 1. Fetch skill gap
      const skillGapRes = await fetch('/api/career/skill-gap', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({ target_role: selectedRole })
      });
      
      // 2. Fetch roadmap
      const roadmapRes = await fetch('/api/career/roadmap', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({ target_role: selectedRole })
      });

      if (skillGapRes.ok && roadmapRes.ok) {
        const gapData = await skillGapRes.json();
        const roadData = await roadmapRes.json();
        setSkillGap(gapData);
        setRoadmap(roadData);
      } else {
        setError('Failed to fetch preparation metrics');
      }
    } catch (err) {
      setError('Could not connect to the server');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchRoadmapAndGaps();
  }, [selectedRole, token]);

  if (!selectedRole) {
    return (
      <div className="max-w-xl mx-auto mt-12 p-6 glass-panel rounded-2xl text-center space-y-4">
        <Compass size={48} className="text-gray-500 mx-auto animate-pulse" />
        <h2 className="text-xl font-bold text-white">No Target Role Selected</h2>
        <p className="text-gray-400 text-sm">
          Please run predictions in the Career Recommender panel first, or navigate back to choose a study track.
        </p>
        <button
          onClick={() => setActivePage('career')}
          className="px-4 py-2 bg-indigo-600 hover:bg-indigo-500 rounded-xl text-white font-semibold text-sm transition-colors cursor-pointer"
        >
          Select Target Role
        </button>
      </div>
    );
  }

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
        <h2 className="text-xl font-bold text-red-400 mb-2">Error Loading Roadmap</h2>
        <p className="text-gray-400 text-sm mb-6">{error}</p>
        <button
          onClick={fetchRoadmapAndGaps}
          className="px-4 py-2 bg-indigo-600 hover:bg-indigo-500 rounded-xl text-white font-semibold text-sm mx-auto transition-colors cursor-pointer"
        >
          Retry
        </button>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
      {/* Back & Title */}
      <div className="flex flex-col sm:flex-row sm:items-center gap-4 justify-between">
        <div className="space-y-1">
          <button
            onClick={() => setActivePage('career')}
            className="flex items-center gap-1.5 text-xs text-indigo-400 hover:text-indigo-300 font-semibold cursor-pointer mb-2"
          >
            <ArrowLeft size={14} /> Back to Predictions
          </button>
          <h1 className="text-2xl sm:text-3xl font-extrabold tracking-tight text-white">
            Preparation Roadmap: {selectedRole}
          </h1>
          <p className="text-gray-400 text-sm">
            Personalized learning path based on your current parsed skills.
          </p>
        </div>

        {/* Score Card */}
        {skillGap && (
          <div className="glass-panel px-5 py-3 rounded-2xl border border-white/5 flex items-center gap-4">
            <div className="text-right">
              <span className="block text-xs text-gray-400 uppercase tracking-widest font-semibold">Skill Readiness</span>
              <span className="text-xl font-extrabold text-indigo-400">{Math.round(skillGap.readiness_score)}% Complete</span>
            </div>
            <div className="w-12 h-12 rounded-xl bg-indigo-500/10 flex items-center justify-center border border-indigo-500/20">
              <Award size={20} className="text-indigo-400" />
            </div>
          </div>
        )}
      </div>

      {/* Grid: Skill gaps (left/top) + Roadmap Steps (right/bottom) */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        
        {/* Left Column: Missing skills & recommendations */}
        <div className="lg:col-span-1 space-y-8">
          <div className="glass-panel p-6 sm:p-8 rounded-3xl border border-white/5 space-y-6">
            <div>
              <h3 className="text-sm font-bold text-white flex items-center gap-2">
                <ListChecks size={16} className="text-indigo-400" /> Skill Gaps Identified
              </h3>
              <p className="text-xs text-gray-500 mt-1">Core skills recommended for {selectedRole} that are missing from your profile.</p>
            </div>

            {skillGap && skillGap.missing_skills?.length > 0 ? (
              <div className="space-y-4">
                {skillGap.missing_skills.map((skill, idx) => (
                  <div key={idx} className="p-4 rounded-xl bg-white/2 border border-white/5 space-y-2">
                    <div className="flex items-center justify-between text-xs">
                      <span className="font-bold text-gray-200">{skill.skill}</span>
                      <span className={`px-2 py-0.5 rounded-full text-[9px] font-bold uppercase tracking-wider ${
                        skill.importance === 'high' 
                          ? 'bg-rose-500/10 text-rose-400 border border-rose-500/10'
                          : 'bg-amber-500/10 text-amber-400 border border-amber-500/10'
                      }`}>
                        {skill.importance} Priority
                      </span>
                    </div>
                    {skill.resource && (
                      <div className="flex items-center gap-1 text-[11px] text-gray-400">
                        <BookOpen size={11} className="text-indigo-400" />
                        <span>Resource: </span>
                        <span className="font-semibold text-indigo-300">{skill.resource}</span>
                      </div>
                    )}
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-xs text-emerald-400 bg-emerald-500/5 border border-emerald-500/10 p-4 rounded-xl font-semibold flex items-center gap-2">
                <CheckCircle2 size={14} /> Outstanding! No critical skill gaps identified.
              </p>
            )}
          </div>
        </div>

        {/* Right Column: Roadmap timeline steps */}
        <div className="lg:col-span-2 space-y-6">
          <div className="glass-panel p-6 sm:p-8 rounded-3xl border border-white/5 space-y-6">
            <h2 className="text-lg font-bold text-white flex items-center gap-2">
              <Compass size={18} className="text-indigo-400" /> Learning Timeline
            </h2>

            {roadmap && roadmap.steps?.length > 0 ? (
              <div className="space-y-6 relative border-l border-white/5 pl-6 ml-3">
                {roadmap.steps.map((step, idx) => (
                  <div key={idx} className="relative space-y-2.5">
                    {/* Circle Node */}
                    <div className="absolute -left-[31px] top-1 bg-[#0b0f19] p-1.5 rounded-full border-2 border-indigo-500/50 text-indigo-400">
                      <Circle size={10} fill="#6366f1" />
                    </div>

                    <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-1">
                      <h4 className="text-sm font-bold text-white">{step.title}</h4>
                      <div className="flex items-center gap-1 text-[10px] text-gray-400 uppercase tracking-wider">
                        <Clock size={10} />
                        <span>{step.duration || 'Flexible'}</span>
                      </div>
                    </div>

                    <p className="text-xs text-gray-400 leading-relaxed">
                      {step.description}
                    </p>

                    {/* Deliverables / subtasks */}
                    {step.topics && step.topics.length > 0 && (
                      <div className="bg-white/1 border border-white/5 p-3.5 rounded-2xl space-y-2 mt-2">
                        <span className="block text-[10px] font-bold uppercase tracking-wider text-indigo-400">Milestone Topics</span>
                        <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                          {step.topics.map((t, i) => (
                            <div key={i} className="flex items-center gap-2 text-xs text-gray-300">
                              <CheckCircle2 size={12} className="text-indigo-500/70" />
                              <span>{t}</span>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-sm text-gray-400 italic">No detailed steps compiled. Choose another target role.</p>
            )}
          </div>
        </div>

      </div>

    </div>
  );
};

export default RoadmapDetails;
