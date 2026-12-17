import React, { useEffect, useState } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { Plus, Trash2, Target, ArrowRight, Sparkles } from 'lucide-react';
import {
  PolarAngleAxis,
  PolarGrid,
  PolarRadiusAxis,
  Radar,
  RadarChart,
  ResponsiveContainer,
  Tooltip,
  Legend,
} from 'recharts';
import { DashboardLayout } from '../components/DashboardLayout';
import { Badge, Card, ErrorBanner, ProgressBar } from '../components/UI';
import { apiRequest } from '../lib/api';

const ROLE_OPTIONS = [
  'Full Stack Developer',
  'Data Scientist',
  'AI/ML Engineer',
  'Cybersecurity Analyst',
  'Cloud Engineer',
  'Data Analyst',
  'UI/UX Designer',
  'DevOps Engineer',
  'Software Developer',
  'Business Analyst',
];

interface SkillItem {
  name: string;
  proficiency: number;
}

export const AnalyzerPage: React.FC = () => {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();

  const [education, setEducation] = useState("Bachelor's in Computer Science");
  const [experienceLevel, setExperienceLevel] = useState('Beginner');
  const [desiredRole, setDesiredRole] = useState(searchParams.get('role') || 'Full Stack Developer');
  const [weeklyHours, setWeeklyHours] = useState(10);
  const [languagesInput, setLanguagesInput] = useState('Python, JavaScript');
  const [interestsInput, setInterestsInput] = useState('Web Development, Cloud');
  const [techSkills, setTechSkills] = useState<SkillItem[]>([
    { name: 'HTML & CSS', proficiency: 70 },
    { name: 'JavaScript', proficiency: 65 },
    { name: 'Git & Version Control', proficiency: 60 },
  ]);
  const [softSkills, setSoftSkills] = useState<SkillItem[]>([
    { name: 'Problem Solving', proficiency: 75 },
    { name: 'Communication', proficiency: 70 },
  ]);

  const [newTechName, setNewTechName] = useState('');
  const [newSoftName, setNewSoftName] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState<any>(null);

  useEffect(() => {
    apiRequest<any>('/api/profile')
      .then((prof) => {
        if (prof.education) setEducation(prof.education);
        if (prof.experience_level) setExperienceLevel(prof.experience_level);
        if (!searchParams.get('role') && prof.desired_role) setDesiredRole(prof.desired_role);
        if (prof.weekly_hours) setWeeklyHours(prof.weekly_hours);
        if (prof.programming_languages?.length) setLanguagesInput(prof.programming_languages.join(', '));
        if (prof.interests?.length) setInterestsInput(prof.interests.join(', '));
        if (prof.technical_skills?.length) setTechSkills(prof.technical_skills);
        if (prof.soft_skills?.length) setSoftSkills(prof.soft_skills);
      })
      .catch(() => {});
  }, [searchParams]);

  const addSkill = (type: 'tech' | 'soft') => {
    if (type === 'tech' && newTechName.trim()) {
      setTechSkills([...techSkills, { name: newTechName.trim(), proficiency: 50 }]);
      setNewTechName('');
    } else if (type === 'soft' && newSoftName.trim()) {
      setSoftSkills([...softSkills, { name: newSoftName.trim(), proficiency: 60 }]);
      setNewSoftName('');
    }
  };

  const handleAnalyze = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const res = await apiRequest<any>('/api/skills/analyze', {
        method: 'POST',
        body: JSON.stringify({
          education,
          experience_level: experienceLevel,
          desired_role: desiredRole,
          weekly_hours: Number(weeklyHours),
          technical_skills: techSkills,
          soft_skills: softSkills,
          programming_languages: languagesInput.split(',').map((s) => s.trim()).filter(Boolean),
          interests: interestsInput.split(',').map((s) => s.trim()).filter(Boolean),
        }),
      });
      setResult(res);
    } catch (err: any) {
      setError(err.message || 'Skill analysis failed.');
    } finally {
      setLoading(false);
    }
  };

  const generateRoadmapFromAnalysis = async () => {
    if (!result) return;
    const missing = (result.missing_skills || []).map((s: any) => s.name);
    await apiRequest('/api/roadmap/generate', {
      method: 'POST',
      body: JSON.stringify({
        target_role: result.target_role,
        weekly_hours: Number(weeklyHours),
        experience_level: experienceLevel,
        missing_skills: missing,
        analysis_id: result.id,
      }),
    });
    navigate('/roadmap');
  };

  const importanceVariant = (imp: string) =>
    imp === 'High' ? 'red' : imp === 'Medium' ? 'orange' : 'slate';

  return (
    <DashboardLayout title="AI-Powered Skill Gap Analyzer">
      <div className="grid lg:grid-cols-12 gap-6">
        {/* Input Form */}
        <Card className="lg:col-span-5 p-6 h-fit">
          <h2 className="font-heading font-semibold text-lg mb-4">Your Current Profile & Skills</h2>
          {error && <div className="mb-4"><ErrorBanner message={error} /></div>}

          <form onSubmit={handleAnalyze} className="space-y-4">
            <div>
              <label className="block text-xs font-semibold uppercase tracking-wide text-slate-500 mb-1">Desired Career Role</label>
              <select
                value={desiredRole}
                onChange={(e) => setDesiredRole(e.target.value)}
                className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-sm"
              >
                {ROLE_OPTIONS.map((r) => (
                  <option key={r} value={r}>{r}</option>
                ))}
              </select>
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-xs font-semibold uppercase tracking-wide text-slate-500 mb-1">Experience</label>
                <select
                  value={experienceLevel}
                  onChange={(e) => setExperienceLevel(e.target.value)}
                  className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-sm"
                >
                  <option>Beginner</option>
                  <option>Intermediate</option>
                  <option>Advanced</option>
                </select>
              </div>
              <div>
                <label className="block text-xs font-semibold uppercase tracking-wide text-slate-500 mb-1">Weekly Hours</label>
                <input
                  type="number"
                  min={1}
                  max={80}
                  value={weeklyHours}
                  onChange={(e) => setWeeklyHours(Number(e.target.value))}
                  className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-sm"
                />
              </div>
            </div>

            <div>
              <label className="block text-xs font-semibold uppercase tracking-wide text-slate-500 mb-1">Education Qualification</label>
              <input
                type="text"
                value={education}
                onChange={(e) => setEducation(e.target.value)}
                className="w-full px-3.5 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-sm"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold uppercase tracking-wide text-slate-500 mb-1">Programming Languages (comma-separated)</label>
              <input
                type="text"
                value={languagesInput}
                onChange={(e) => setLanguagesInput(e.target.value)}
                placeholder="Python, JavaScript, SQL"
                className="w-full px-3.5 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-sm"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold uppercase tracking-wide text-slate-500 mb-1">Areas of Interest</label>
              <input
                type="text"
                value={interestsInput}
                onChange={(e) => setInterestsInput(e.target.value)}
                placeholder="Web Development, AI"
                className="w-full px-3.5 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-sm"
              />
            </div>

            {/* Technical Skills List */}
            <div>
              <label className="block text-xs font-semibold uppercase tracking-wide text-slate-500 mb-2">Technical Skills & Proficiency</label>
              <div className="space-y-2 max-h-48 overflow-y-auto pr-1">
                {techSkills.map((sk, idx) => (
                  <div key={idx} className="flex items-center gap-2 bg-slate-50 dark:bg-slate-800/60 p-2 rounded-xl">
                    <span className="text-xs font-medium flex-1 truncate">{sk.name}</span>
                    <input
                      type="range"
                      min={0}
                      max={100}
                      value={sk.proficiency}
                      onChange={(e) => {
                        const copy = [...techSkills];
                        copy[idx].proficiency = Number(e.target.value);
                        setTechSkills(copy);
                      }}
                      className="w-24 accent-blue-600"
                    />
                    <span className="text-xs w-8 text-right font-semibold">{sk.proficiency}%</span>
                    <button
                      type="button"
                      onClick={() => setTechSkills(techSkills.filter((_, i) => i !== idx))}
                      className="text-slate-400 hover:text-rose-500"
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                  </div>
                ))}
              </div>
              <div className="flex gap-2 mt-2">
                <input
                  type="text"
                  value={newTechName}
                  onChange={(e) => setNewTechName(e.target.value)}
                  placeholder="Add technical skill (e.g. React)"
                  className="flex-1 px-3 py-1.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-xs"
                />
                <button
                  type="button"
                  onClick={() => addSkill('tech')}
                  className="px-3 py-1.5 rounded-xl bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 text-xs font-semibold inline-flex items-center gap-1"
                >
                  <Plus className="w-3.5 h-3.5" /> Add
                </button>
              </div>
            </div>

            {/* Soft Skills List */}
            <div>
              <label className="block text-xs font-semibold uppercase tracking-wide text-slate-500 mb-2">Soft Skills & Proficiency</label>
              <div className="space-y-2 max-h-36 overflow-y-auto pr-1">
                {softSkills.map((sk, idx) => (
                  <div key={idx} className="flex items-center gap-2 bg-slate-50 dark:bg-slate-800/60 p-2 rounded-xl">
                    <span className="text-xs font-medium flex-1 truncate">{sk.name}</span>
                    <input
                      type="range"
                      min={0}
                      max={100}
                      value={sk.proficiency}
                      onChange={(e) => {
                        const copy = [...softSkills];
                        copy[idx].proficiency = Number(e.target.value);
                        setSoftSkills(copy);
                      }}
                      className="w-24 accent-teal-600"
                    />
                    <span className="text-xs w-8 text-right font-semibold">{sk.proficiency}%</span>
                    <button
                      type="button"
                      onClick={() => setSoftSkills(softSkills.filter((_, i) => i !== idx))}
                      className="text-slate-400 hover:text-rose-500"
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                  </div>
                ))}
              </div>
              <div className="flex gap-2 mt-2">
                <input
                  type="text"
                  value={newSoftName}
                  onChange={(e) => setNewSoftName(e.target.value)}
                  placeholder="Add soft skill (e.g. Leadership)"
                  className="flex-1 px-3 py-1.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-xs"
                />
                <button
                  type="button"
                  onClick={() => addSkill('soft')}
                  className="px-3 py-1.5 rounded-xl bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 text-xs font-semibold inline-flex items-center gap-1"
                >
                  <Plus className="w-3.5 h-3.5" /> Add
                </button>
              </div>
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full py-3 rounded-xl bg-blue-600 hover:bg-blue-700 disabled:opacity-60 text-white font-semibold text-sm transition-colors flex items-center justify-center gap-2"
            >
              <Target className="w-4 h-4" />
              {loading ? 'Analyzing Skill Gaps...' : 'Analyze My Skill Gap'}
            </button>
          </form>
        </Card>

        {/* Results Panel */}
        <div className="lg:col-span-7 space-y-6">
          {!result ? (
            <Card className="p-10 text-center space-y-3">
              <div className="w-12 h-12 rounded-2xl bg-blue-50 dark:bg-blue-950/60 text-blue-600 mx-auto flex items-center justify-center">
                <Target className="w-6 h-6" />
              </div>
              <h3 className="font-heading font-semibold text-lg">Ready to Benchmark Your Skills</h3>
              <p className="text-sm text-slate-500 max-w-md mx-auto">
                Enter your current technical skills, soft skills, and target career role on the left, then click <strong>Analyze My Skill Gap</strong> to calculate your weighted readiness score.
              </p>
            </Card>
          ) : (
            <>
              {/* Score Overview */}
              <Card className="p-6">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                  <div>
                    <Badge variant="teal">{result.target_role}</Badge>
                    <h3 className="font-heading text-3xl font-bold mt-2">
                      {result.readiness_score}% <span className="text-base font-normal text-slate-500">Career Readiness</span>
                    </h3>
                    <p className="text-xs text-slate-500 mt-1">
                      Technical: <strong>{result.technical_score}%</strong> • Soft Skills: <strong>{result.soft_skill_score}%</strong>
                    </p>
                  </div>
                  <button
                    onClick={generateRoadmapFromAnalysis}
                    className="px-4 py-2.5 rounded-xl bg-teal-600 hover:bg-teal-700 text-white text-sm font-semibold inline-flex items-center gap-1.5 shrink-0"
                  >
                    Generate Roadmap <ArrowRight className="w-4 h-4" />
                  </button>
                </div>
                <p className="mt-4 p-3 rounded-xl bg-slate-50 dark:bg-slate-800/60 text-xs text-slate-600 dark:text-slate-300 border border-slate-200 dark:border-slate-700">
                  <strong>Methodology:</strong> {result.methodology_notes}
                </p>
              </Card>

              {/* Radar Chart */}
              <Card className="p-6">
                <h3 className="font-heading font-semibold text-base mb-2">Current vs. Required Proficiency</h3>
                <div className="h-72 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <RadarChart data={(result.skill_comparison || []).slice(0, 8)}>
                      <PolarGrid />
                      <PolarAngleAxis dataKey="name" tick={{ fontSize: 10 }} />
                      <PolarRadiusAxis angle={30} domain={[0, 100]} tick={{ fontSize: 10 }} />
                      <Radar name="Current" dataKey="current_proficiency" stroke="#2563EB" fill="#2563EB" fillOpacity={0.35} />
                      <Radar name="Required" dataKey="required_proficiency" stroke="#0D9488" fill="#0D9488" fillOpacity={0.2} />
                      <Legend />
                      <Tooltip />
                    </RadarChart>
                  </ResponsiveContainer>
                </div>
              </Card>

              {/* Categorized Skills */}
              <div className="grid sm:grid-cols-3 gap-4">
                <Card className="p-4">
                  <h4 className="font-semibold text-sm text-emerald-700 dark:text-emerald-400 mb-3">
                    Existing Skills ({result.existing_skills.length})
                  </h4>
                  <div className="space-y-2">
                    {result.existing_skills.length === 0 ? (
                      <p className="text-xs text-slate-500">None meeting full target yet.</p>
                    ) : (
                      result.existing_skills.map((s: any) => (
                        <div key={s.name} className="text-xs p-2 rounded-lg bg-emerald-50 dark:bg-emerald-950/30">
                          <p className="font-medium">{s.name}</p>
                          <p className="text-emerald-700 dark:text-emerald-400">{s.current_proficiency}% / {s.required_proficiency}%</p>
                        </div>
                      ))
                    )}
                  </div>
                </Card>

                <Card className="p-4">
                  <h4 className="font-semibold text-sm text-orange-600 mb-3">
                    Needs Improvement ({result.improvement_skills.length})
                  </h4>
                  <div className="space-y-2">
                    {result.improvement_skills.length === 0 ? (
                      <p className="text-xs text-slate-500">No partial gaps.</p>
                    ) : (
                      result.improvement_skills.map((s: any) => (
                        <div key={s.name} className="text-xs p-2 rounded-lg bg-orange-50 dark:bg-orange-950/30 space-y-1">
                          <div className="flex justify-between items-center">
                            <span className="font-medium">{s.name}</span>
                            <Badge variant={importanceVariant(s.importance)}>{s.importance}</Badge>
                          </div>
                          <ProgressBar value={(s.current_proficiency / s.required_proficiency) * 100} color="orange" height="h-1.5" />
                          <p className="text-slate-500">{s.current_proficiency}% / {s.required_proficiency}%</p>
                        </div>
                      ))
                    )}
                  </div>
                </Card>

                <Card className="p-4">
                  <h4 className="font-semibold text-sm text-rose-600 mb-3">
                    Missing Skills ({result.missing_skills.length})
                  </h4>
                  <div className="space-y-2">
                    {result.missing_skills.length === 0 ? (
                      <p className="text-xs text-slate-500">No missing skills!</p>
                    ) : (
                      result.missing_skills.map((s: any) => (
                        <div key={s.name} className="text-xs p-2 rounded-lg bg-rose-50 dark:bg-rose-950/30 flex items-center justify-between gap-1">
                          <span className="font-medium">{s.name}</span>
                          <Badge variant={importanceVariant(s.importance)}>{s.importance}</Badge>
                        </div>
                      ))
                    )}
                  </div>
                </Card>
              </div>

              {/* Recommendations */}
              <Card className="p-6">
                <div className="flex items-center justify-between mb-3">
                  <h3 className="font-heading font-semibold text-base flex items-center gap-2">
                    <Sparkles className="w-4 h-4 text-orange-500" /> Personalized Recommendations
                  </h3>
                  <Badge variant="lavender">Source: {result.ai_source}</Badge>
                </div>
                <div className="space-y-3">
                  {(result.recommendations || []).map((r: any, idx: number) => (
                    <div key={idx} className="p-3.5 rounded-xl border border-slate-200 dark:border-slate-800">
                      <div className="flex items-center justify-between">
                        <p className="font-semibold text-sm">{r.title}</p>
                        <Badge variant={importanceVariant(r.priority)}>{r.priority} Priority</Badge>
                      </div>
                      <p className="text-xs text-slate-600 dark:text-slate-400 mt-1">{r.action}</p>
                    </div>
                  ))}
                </div>
              </Card>
            </>
          )}
        </div>
      </div>
    </DashboardLayout>
  );
};
