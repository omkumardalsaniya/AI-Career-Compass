import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import { 
  Terminal, Award, CheckCircle2, XCircle, HelpCircle, 
  ArrowRight, BookOpen, Play, RotateCcw, ChevronDown, ChevronUp,
  BrainCircuit, Database, Coffee, Cpu, Code2, ShieldAlert,
  Clock, Calendar, User, AlignLeft, Info
} from 'lucide-react';

const DOMAINS = [
  { 
    id: 'Python', 
    name: 'Python Development', 
    description: 'GIL, decorators, generators, memory management, and OOP concepts.', 
    icon: Code2, 
    color: 'from-blue-500/20 to-cyan-500/20 border-blue-500/30 text-blue-400' 
  },
  { 
    id: 'SQL', 
    name: 'SQL Databases', 
    description: 'Joins, aggregations, window functions, indexing, normalization, and ACID.', 
    icon: Database, 
    color: 'from-amber-500/20 to-orange-500/20 border-amber-500/30 text-amber-400' 
  },
  { 
    id: 'Machine Learning', 
    name: 'Machine Learning', 
    description: 'Ensembles, bias-variance, regularization, metrics, and SVM/PCA concepts.', 
    icon: BrainCircuit, 
    color: 'from-purple-500/20 to-indigo-500/20 border-purple-500/30 text-purple-400' 
  },
  { 
    id: 'DSA', 
    name: 'Data Structures & Algos', 
    description: 'Trees, BST, heaps, sorting algorithms, graphs, and Big-O complexities.', 
    icon: Cpu, 
    color: 'from-emerald-500/20 to-teal-500/20 border-emerald-500/30 text-emerald-400' 
  },
  { 
    id: 'React', 
    name: 'React / Frontend', 
    description: 'Virtual DOM, reconciliation, hooks, state management, and performance.', 
    icon: Code2, 
    color: 'from-cyan-500/20 to-blue-500/20 border-cyan-500/30 text-cyan-400' 
  },
  { 
    id: 'Java', 
    name: 'Java Development', 
    description: 'JVM architecture, Collections, multithreading, volatile, and garbage collection.', 
    icon: Coffee, 
    color: 'from-red-500/20 to-rose-500/20 border-red-500/30 text-rose-400' 
  },
  { 
    id: 'DevOps', 
    name: 'DevOps & Docker', 
    description: 'CI/CD pipelines, Docker, Kubernetes, Nginx, reverse proxies, and deployments.', 
    icon: Cpu, 
    color: 'from-sky-500/20 to-indigo-500/20 border-sky-500/30 text-sky-400' 
  },
  { 
    id: 'Behavioral', 
    name: 'Behavioral & HR', 
    description: 'STAR method, conflict resolution, leadership, ownership, and growth mindset.', 
    icon: User, 
    color: 'from-pink-500/20 to-rose-500/20 border-pink-500/30 text-pink-400' 
  }
];

const InterviewCoach = () => {
  const { token } = useAuth();
  
  // App navigation state: 'select' | 'quiz' | 'report'
  const [activeTab, setActiveTab] = useState('select');
  const [selectedDomain, setSelectedDomain] = useState('');
  
  // Quiz states
  const [questions, setQuestions] = useState([]);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [answers, setAnswers] = useState([]); // stores objects matching MCQAnswerEntry schema
  const [selectedOption, setSelectedOption] = useState(null); // 'A', 'B', 'C', 'D' for the current question
  
  // API loading & error states
  const [loading, setLoading] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');
  
  // Completed report & history states
  const [report, setReport] = useState(null);
  const [history, setHistory] = useState([]);
  const [expandedIndex, setExpandedIndex] = useState(null); // tracking expanded question accordion

  // Fetch past attempts on load
  useEffect(() => {
    if (token) {
      fetchHistory();
    }
  }, [token]);

  const fetchHistory = async () => {
    try {
      const response = await fetch('/api/interview/history', {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (response.ok) {
        const data = await response.json();
        // Only keep MCQ sessions
        const mcqSessions = data.filter(s => s.topic.startsWith('MCQ: '));
        setHistory(mcqSessions);
      }
    } catch (err) {
      console.error('Error fetching interview history:', err);
    }
  };

  const handleStartMCQ = async () => {
    if (!selectedDomain) return;

    setLoading(true);
    setError('');
    setQuestions([]);
    setCurrentIndex(0);
    setAnswers([]);
    setSelectedOption(null);
    setReport(null);

    try {
      const response = await fetch('/api/interview/mcq/generate', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({ topic: selectedDomain })
      });

      if (response.ok) {
        const data = await response.json();
        setQuestions(data.questions);
        setActiveTab('quiz');
      } else {
        const err = await response.json();
        setError(err.detail || 'Failed to generate MCQ questions.');
      }
    } catch (err) {
      setError('Could not connect to the server. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleNext = () => {
    const currentQ = questions[currentIndex];
    const studentAns = selectedOption || 'Skip';
    const isCorrect = studentAns !== 'Skip' && studentAns.toUpperCase() === currentQ.correct_answer.toUpperCase();

    // Store this answer following the MCQAnswerEntry schema
    const answerEntry = {
      question_number: currentQ.question_number,
      question: currentQ.question,
      options: currentQ.options,
      student_answer: studentAns,
      correct_answer: currentQ.correct_answer,
      explanation: currentQ.explanation,
      is_correct: isCorrect
    };

    const updatedAnswers = [...answers, answerEntry];
    setAnswers(updatedAnswers);

    // Reset option for next question
    setSelectedOption(null);

    if (currentIndex < questions.length - 1) {
      setCurrentIndex(prev => prev + 1);
    } else {
      // Last question completed, submit to backend
      submitMCQAssessment(updatedAnswers);
    }
  };

  const submitMCQAssessment = async (finalAnswers) => {
    setSubmitting(true);
    setError('');

    try {
      const response = await fetch('/api/interview/mcq/submit', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({
          topic: selectedDomain,
          answers: finalAnswers
        })
      });

      if (response.ok) {
        const reportData = await response.json();
        setReport(reportData);
        setActiveTab('report');
        fetchHistory(); // Refresh attempts history
      } else {
        const err = await response.json();
        setError(err.detail || 'Failed to submit MCQ assessment.');
      }
    } catch (err) {
      setError('Connection error. Failed to finalize report.');
    } finally {
      setSubmitting(false);
    }
  };

  // Loads a report from history database entry
  const handleViewPastReport = (session) => {
    const topicName = session.topic.replace('MCQ: ', '');
    const dataList = session.session_data; // list of MCQAnswerEntry items

    // Calculate metrics locally
    const totalQ = dataList.length;
    let correct = 0;
    let wrong = 0;
    let skipped = 0;

    dataList.forEach(item => {
      if (item.student_answer.toUpperCase() === 'SKIP') {
        skipped++;
      } else if (item.is_correct) {
        correct++;
      } else {
        wrong++;
      }
    });

    const reportObj = {
      topic: topicName,
      total_score: correct * 10,
      total_questions: totalQ,
      correct_count: correct,
      wrong_count: wrong,
      skipped_count: skipped,
      success_percentage: totalQ > 0 ? (correct / totalQ) * 100 : 0,
      detailed_review: dataList
    };

    setReport(reportObj);
    setSelectedDomain(topicName);
    setActiveTab('report');
  };

  const toggleAccordion = (index) => {
    setExpandedIndex(expandedIndex === index ? null : index);
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
      {/* Header Banner */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-white/5 pb-6">
        <div>
          <h1 className="text-2xl sm:text-4xl font-extrabold tracking-tight text-white flex items-center gap-3">
            <Terminal className="text-indigo-500" size={32} /> AI Interview Coach
          </h1>
          <p className="text-gray-400 text-sm mt-2 max-w-2xl">
            Put your tech skills to the test with our 10-question MCQ Assessment round. Select your domain, get evaluated, and review structured explanations for each response.
          </p>
        </div>

        {activeTab !== 'select' && (
          <button
            onClick={() => {
              setActiveTab('select');
              setReport(null);
            }}
            className="flex items-center gap-2 py-2.5 px-5 rounded-xl border border-white/10 bg-white/5 text-gray-300 hover:text-white hover:bg-white/10 text-sm font-semibold transition-all cursor-pointer w-fit"
          >
            <RotateCcw size={16} /> Exit Assessment
          </button>
        )}
      </div>

      {error && (
        <div className="p-4 rounded-2xl bg-red-500/10 border border-red-500/20 text-red-400 text-sm flex items-start gap-3">
          <ShieldAlert className="flex-shrink-0 mt-0.5" size={18} />
          <span>{error}</span>
        </div>
      )}

      {/* Screen 1: Selection & Past History */}
      {activeTab === 'select' && (
        <div className="space-y-8 animate-fade-in">
          
          {/* Domain Selection Section */}
          <div className="space-y-4">
            <h2 className="text-lg font-bold text-gray-200 flex items-center gap-2">
              <Award className="text-indigo-400" size={20} /> Select Interview Domain
            </h2>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
              {DOMAINS.map((domain) => {
                const IconComponent = domain.icon;
                const isSelected = selectedDomain === domain.id;
                return (
                  <div
                    key={domain.id}
                    onClick={() => setSelectedDomain(domain.id)}
                    className={`glass-panel p-6 rounded-3xl border transition-all duration-300 cursor-pointer flex flex-col justify-between h-56 group relative overflow-hidden ${
                      isSelected
                        ? `bg-gradient-to-br ${domain.color} border-white/20 shadow-xl shadow-indigo-500/10 scale-[1.02]`
                        : 'border-white/5 hover:border-white/10 hover:bg-white/3 hover:scale-[1.01]'
                    }`}
                  >
                    {/* Background Subtle Icon Glow */}
                    <IconComponent className={`absolute -right-4 -bottom-4 w-28 h-28 opacity-[0.02] group-hover:opacity-[0.04] transition-opacity ${isSelected ? 'opacity-[0.06]' : ''}`} />

                    <div className="space-y-3 relative z-10">
                      <div className={`w-12 h-12 rounded-2xl flex items-center justify-center bg-white/5 border border-white/5 ${isSelected ? 'text-white bg-white/10' : 'text-gray-400 group-hover:text-gray-200'}`}>
                        <IconComponent size={24} />
                      </div>
                      <div>
                        <h3 className="font-bold text-white text-base">{domain.name}</h3>
                        <p className="text-xs text-gray-400 mt-1 line-clamp-3 leading-relaxed">{domain.description}</p>
                      </div>
                    </div>

                    <div className="flex items-center justify-between mt-4 border-t border-white/5 pt-3 relative z-10">
                      <span className="text-xs font-semibold text-gray-400">10 Questions</span>
                      <span className={`text-xs font-bold flex items-center gap-1 transition-all ${isSelected ? 'text-white' : 'text-indigo-400 group-hover:translate-x-1'}`}>
                        {isSelected ? 'Selected' : 'Select'} <ArrowRight size={12} />
                      </span>
                    </div>
                  </div>
                );
              })}
            </div>

            <div className="flex justify-center pt-4">
              <button
                disabled={loading || !selectedDomain}
                onClick={handleStartMCQ}
                className="flex items-center justify-center gap-2 py-3.5 px-10 rounded-2xl bg-indigo-600 hover:bg-indigo-500 disabled:bg-gray-800 disabled:text-gray-600 disabled:cursor-not-allowed text-white font-bold text-sm tracking-wider uppercase transition-all shadow-xl shadow-indigo-600/20 cursor-pointer"
              >
                {loading ? (
                  <>
                    <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                    <span>Generating Assessment...</span>
                  </>
                ) : (
                  <>
                    <Play size={16} />
                    <span>Start Mock MCQ Round</span>
                  </>
                )}
              </button>
            </div>
          </div>

          {/* Past Attempts Section */}
          <div className="space-y-4 pt-4 border-t border-white/5">
            <h2 className="text-lg font-bold text-gray-200 flex items-center gap-2">
              <Clock className="text-purple-400" size={20} /> Past MCQ Attempts
            </h2>

            {history.length > 0 ? (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {history.map((session) => {
                  const topicName = session.topic.replace('MCQ: ', '');
                  const score = session.session_data ? session.session_data.filter(i => i.is_correct).length * 10 : 0;
                  const date = new Date(session.conducted_at).toLocaleDateString(undefined, {
                    month: 'short',
                    day: 'numeric',
                    year: 'numeric'
                  });

                  return (
                    <div 
                      key={session.id}
                      className="glass-panel p-5 rounded-2xl border border-white/5 flex flex-col justify-between hover:border-white/10 transition-colors"
                    >
                      <div className="flex items-start justify-between">
                        <div>
                          <span className="text-xs px-2.5 py-0.5 rounded-full bg-indigo-500/10 text-indigo-300 border border-indigo-500/10 font-semibold">
                            {topicName}
                          </span>
                          <h4 className="text-sm font-bold text-white mt-2">Mock Quiz Report</h4>
                        </div>
                        <div className="text-right">
                          <span className="text-lg font-black text-white">{score}</span>
                          <span className="text-xs text-gray-500 block">Score</span>
                        </div>
                      </div>

                      <div className="flex items-center justify-between border-t border-white/5 pt-4 mt-4 text-xs">
                        <span className="text-gray-400 flex items-center gap-1">
                          <Calendar size={12} /> {date}
                        </span>
                        <button
                          onClick={() => handleViewPastReport(session)}
                          className="text-indigo-400 hover:text-indigo-300 font-bold flex items-center gap-1 cursor-pointer"
                        >
                          View Report <ArrowRight size={12} />
                        </button>
                      </div>
                    </div>
                  );
                })}
              </div>
            ) : (
              <div className="glass-panel p-8 rounded-2xl border border-white/5 flex flex-col items-center justify-center text-center text-gray-500">
                <HelpCircle size={28} className="mb-2 text-gray-600" />
                <p className="text-xs">No MCQ assessments taken yet. Choose a domain above to start.</p>
              </div>
            )}
          </div>

        </div>
      )}

      {/* Screen 2: Active Test Panel */}
      {activeTab === 'quiz' && questions.length > 0 && (
        <div className="max-w-3xl mx-auto glass-panel p-6 sm:p-10 rounded-3xl border border-white/5 space-y-8 animate-fade-in">
          
          {/* Progress bar */}
          <div className="space-y-2">
            <div className="flex justify-between items-center text-xs">
              <span className="text-indigo-400 font-bold uppercase tracking-wider">
                Question {currentIndex + 1} of {questions.length}
              </span>
              <span className="text-gray-400">
                {Math.round(((currentIndex) / questions.length) * 100)}% Complete
              </span>
            </div>
            <div className="h-2 w-full bg-white/5 rounded-full overflow-hidden">
              <div 
                className="h-full bg-gradient-to-r from-indigo-500 to-purple-500 rounded-full transition-all duration-300"
                style={{ width: `${((currentIndex) / questions.length) * 100}%` }}
              ></div>
            </div>
          </div>

          {/* Question Text */}
          <div className="space-y-4">
            <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-lg bg-white/5 border border-white/5 text-gray-300 text-xs">
              <Info size={13} className="text-indigo-400" /> Choose the best answer from below:
            </div>
            <h2 className="text-lg sm:text-xl font-bold text-white leading-relaxed font-sans">
              {questions[currentIndex].question}
            </h2>
          </div>

          {/* Options List */}
          <div className="grid grid-cols-1 gap-4">
            {['A', 'B', 'C', 'D'].map((label) => {
              const optionText = questions[currentIndex].options[label];
              const isSelected = selectedOption === label;
              return (
                <button
                  key={label}
                  onClick={() => setSelectedOption(label)}
                  className={`w-full text-left p-5 rounded-2xl border transition-all flex items-start gap-4 group cursor-pointer ${
                    isSelected
                      ? 'bg-indigo-600/10 border-indigo-500 text-white shadow-lg shadow-indigo-500/5'
                      : 'border-white/5 bg-white/1 text-gray-300 hover:border-white/10 hover:bg-white/3'
                  }`}
                >
                  <div className={`w-7 h-7 rounded-xl flex-shrink-0 flex items-center justify-center font-bold text-xs border transition-colors ${
                    isSelected
                      ? 'bg-indigo-500 border-indigo-400 text-white'
                      : 'bg-white/5 border-white/10 text-gray-400 group-hover:border-white/20 group-hover:text-white'
                  }`}>
                    {label}
                  </div>
                  <span className="text-sm pt-0.5 leading-relaxed">{optionText}</span>
                </button>
              );
            })}
          </div>

          {/* Controls Footer */}
          <div className="flex flex-col sm:flex-row items-center justify-between gap-4 pt-6 border-t border-white/5">
            <button
              onClick={() => {
                setSelectedOption(null); // Ensure option is deselected
                handleNext();
              }}
              className="w-full sm:w-auto py-2.5 px-6 rounded-xl border border-dashed border-white/10 hover:border-white/20 text-gray-400 hover:text-white hover:bg-white/5 text-sm font-semibold transition-all cursor-pointer"
            >
              Skip Question
            </button>

            <button
              disabled={submitting}
              onClick={handleNext}
              className="w-full sm:w-auto flex items-center justify-center gap-2 py-3 px-8 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white font-bold text-sm transition-all shadow-lg shadow-indigo-600/20 cursor-pointer"
            >
              {submitting ? (
                <>
                  <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                  <span>Evaluating Answers...</span>
                </>
              ) : (
                <>
                  <span>{selectedOption ? 'Confirm & Next' : 'Skip & Next'}</span>
                  <ArrowRight size={14} />
                </>
              )}
            </button>
          </div>

        </div>
      )}

      {/* Screen 3: Performance Report */}
      {activeTab === 'report' && report && (
        <div className="space-y-8 animate-fade-in max-w-4xl mx-auto">
          
          {/* Main Evaluation Card */}
          <div className="glass-panel p-6 sm:p-10 rounded-3xl border border-white/5 grid grid-cols-1 md:grid-cols-12 gap-8 items-center bg-gradient-to-br from-white/[0.01] to-white/[0.02]">
            
            {/* Success Ring Gauge (5 Columns) */}
            <div className="md:col-span-5 flex flex-col items-center justify-center border-b md:border-b-0 md:border-r border-white/5 pb-6 md:pb-0 md:pr-8">
              <div className="relative w-44 h-44 flex items-center justify-center">
                
                {/* Background Ring */}
                <svg className="absolute w-full h-full transform -rotate-90">
                  <circle
                    cx="88"
                    cy="88"
                    r="76"
                    className="stroke-white/5"
                    strokeWidth="12"
                    fill="transparent"
                  />
                  
                  {/* Dynamic Progress Ring */}
                  <circle
                    cx="88"
                    cy="88"
                    r="76"
                    className="stroke-indigo-500 transition-all duration-1000"
                    strokeWidth="12"
                    strokeDasharray={2 * Math.PI * 76}
                    strokeDashoffset={2 * Math.PI * 76 * (1 - report.success_percentage / 100)}
                    strokeLinecap="round"
                    fill="transparent"
                  />
                </svg>
                
                {/* Stats Center Text */}
                <div className="text-center">
                  <span className="text-4xl font-black text-white">{Math.round(report.success_percentage)}%</span>
                  <span className="text-xs text-gray-400 block mt-1 uppercase tracking-widest font-semibold">Success</span>
                </div>
              </div>

              <div className="mt-4 text-center">
                <span className="text-xs px-3 py-1 rounded-full bg-white/5 border border-white/5 text-gray-400 font-semibold">
                  Domain: {report.topic}
                </span>
              </div>
            </div>

            {/* Score Stats Detail (7 Columns) */}
            <div className="md:col-span-7 space-y-6">
              <div>
                <h2 className="text-xl sm:text-2xl font-black text-white">MCQ Performance Evaluation Report</h2>
                <p className="text-xs text-gray-400 mt-1">Review your score metrics and check your strengths/weakness breakdown below.</p>
              </div>

              <div className="grid grid-cols-2 gap-4">
                
                <div className="p-4 rounded-2xl bg-white/2 border border-white/5">
                  <span className="text-xs text-gray-500 block uppercase font-bold tracking-wider">Total Score</span>
                  <span className="text-xl sm:text-2xl font-black text-white mt-1">{report.total_score} <span className="text-xs text-gray-400 font-normal">pts</span></span>
                </div>

                <div className="p-4 rounded-2xl bg-emerald-500/5 border border-emerald-500/10">
                  <span className="text-xs text-emerald-500/70 block uppercase font-bold tracking-wider">Correct</span>
                  <span className="text-xl sm:text-2xl font-black text-emerald-400 mt-1">{report.correct_count} <span className="text-xs text-gray-400 font-normal">/ {report.total_questions}</span></span>
                </div>

                <div className="p-4 rounded-2xl bg-red-500/5 border border-red-500/10">
                  <span className="text-xs text-red-500/70 block uppercase font-bold tracking-wider">Incorrect</span>
                  <span className="text-xl sm:text-2xl font-black text-red-400 mt-1">{report.wrong_count} <span className="text-xs text-gray-400 font-normal">/ {report.total_questions}</span></span>
                </div>

                <div className="p-4 rounded-2xl bg-amber-500/5 border border-amber-500/10">
                  <span className="text-xs text-amber-500/70 block uppercase font-bold tracking-wider">Skipped</span>
                  <span className="text-xl sm:text-2xl font-black text-amber-400 mt-1">{report.skipped_count} <span className="text-xs text-gray-400 font-normal">/ {report.total_questions}</span></span>
                </div>

              </div>

              <div className="flex gap-4">
                <button
                  onClick={handleStartMCQ}
                  className="flex-1 py-3 px-6 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white font-bold text-sm transition-all shadow-lg shadow-indigo-600/20 text-center cursor-pointer"
                >
                  Retake Assessment
                </button>
                <button
                  onClick={() => {
                    setActiveTab('select');
                    setReport(null);
                  }}
                  className="flex-1 py-3 px-6 rounded-xl border border-white/10 bg-white/5 text-gray-300 hover:text-white hover:bg-white/10 font-bold text-sm transition-all text-center cursor-pointer"
                >
                  Choose Another Topic
                </button>
              </div>

            </div>

          </div>

          {/* Accordion Questions Review List */}
          <div className="space-y-4">
            <h3 className="text-lg font-bold text-gray-200 flex items-center gap-2">
              <BookOpen className="text-indigo-400" size={20} /> Detailed Question Review
            </h3>

            <div className="space-y-3">
              {report.detailed_review.map((item, idx) => {
                const isExpanded = expandedIndex === idx;
                
                // Determine styling based on correctness
                let borderStyle = 'border-white/5 bg-white/1';
                let statusBadge = null;

                if (item.student_answer.toUpperCase() === 'SKIP') {
                  borderStyle = 'border-amber-500/10 bg-amber-500/[0.01] hover:border-amber-500/20';
                  statusBadge = (
                    <span className="text-xs px-2.5 py-0.5 rounded-full bg-amber-500/10 text-amber-300 border border-amber-500/10 font-semibold">
                      Skipped
                    </span>
                  );
                } else if (item.is_correct) {
                  borderStyle = 'border-emerald-500/10 bg-emerald-500/[0.01] hover:border-emerald-500/20';
                  statusBadge = (
                    <span className="text-xs px-2.5 py-0.5 rounded-full bg-emerald-500/10 text-emerald-300 border border-emerald-500/10 font-semibold flex items-center gap-1">
                      <CheckCircle2 size={12} /> Correct
                    </span>
                  );
                } else {
                  borderStyle = 'border-red-500/10 bg-red-500/[0.01] hover:border-red-500/20';
                  statusBadge = (
                    <span className="text-xs px-2.5 py-0.5 rounded-full bg-red-500/10 text-red-300 border border-red-500/10 font-semibold flex items-center gap-1">
                      <XCircle size={12} /> Incorrect
                    </span>
                  );
                }

                return (
                  <div
                    key={idx}
                    className={`glass-panel rounded-2xl border transition-all ${borderStyle}`}
                  >
                    {/* Header trigger */}
                    <div
                      onClick={() => toggleAccordion(idx)}
                      className="px-6 py-5 flex items-center justify-between gap-4 cursor-pointer select-none"
                    >
                      <div className="flex items-center gap-4 min-w-0">
                        <span className="text-xs text-gray-500 font-bold flex-shrink-0">
                          Q{item.question_number}
                        </span>
                        <h4 className="text-sm font-bold text-white truncate min-w-0 pr-2">
                          {item.question}
                        </h4>
                      </div>
                      
                      <div className="flex items-center gap-3 flex-shrink-0">
                        {statusBadge}
                        {isExpanded ? <ChevronUp size={16} className="text-gray-400" /> : <ChevronDown size={16} className="text-gray-400" />}
                      </div>
                    </div>

                    {/* Expandable Body */}
                    {isExpanded && (
                      <div className="px-6 pb-6 pt-1 border-t border-white/5 space-y-5 animate-slide-down">
                        
                        {/* Full Question Text */}
                        <div className="text-sm text-gray-300 leading-relaxed font-semibold">
                          {item.question}
                        </div>

                        {/* Options Grid */}
                        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                          {['A', 'B', 'C', 'D'].map((label) => {
                            const optionText = item.options[label];
                            const isCorrectAns = label.toUpperCase() === item.correct_answer.toUpperCase();
                            const isStudentAns = label.toUpperCase() === item.student_answer.toUpperCase();

                            let optionStyle = 'border-white/5 bg-white/2 text-gray-300';
                            if (isCorrectAns) {
                              optionStyle = 'border-emerald-500/30 bg-emerald-500/5 text-emerald-300 font-semibold';
                            } else if (isStudentAns && !isCorrectAns) {
                              optionStyle = 'border-red-500/30 bg-red-500/5 text-red-300 font-semibold';
                            }

                            return (
                              <div
                                key={label}
                                className={`p-4 rounded-xl border flex items-start gap-3 text-xs leading-relaxed ${optionStyle}`}
                              >
                                <div className={`w-5 h-5 rounded-md flex-shrink-0 flex items-center justify-center font-bold text-[10px] border ${
                                  isCorrectAns
                                    ? 'bg-emerald-500 border-emerald-400 text-white'
                                    : isStudentAns
                                      ? 'bg-red-500 border-red-400 text-white'
                                      : 'bg-white/5 border-white/10 text-gray-400'
                                }`}>
                                  {label}
                                </div>
                                <span>{optionText}</span>
                              </div>
                            );
                          })}
                        </div>

                        {/* Explanation block */}
                        <div className="p-4 rounded-xl bg-indigo-500/5 border border-indigo-500/10 text-xs text-gray-300 space-y-1">
                          <span className="font-extrabold text-indigo-400 uppercase tracking-widest block mb-1">Explanation</span>
                          <p className="leading-relaxed">{item.explanation}</p>
                        </div>

                      </div>
                    )}
                  </div>
                );
              })}
            </div>
          </div>

        </div>
      )}
    </div>
  );
};

export default InterviewCoach;
