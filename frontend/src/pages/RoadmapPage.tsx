import React, { useEffect, useState } from 'react';
import { jsPDF } from 'jspdf';
import { CheckCircle2, Circle, Download, Map, Plus, Trash2 } from 'lucide-react';
import { DashboardLayout } from '../components/DashboardLayout';
import { Badge, Card, ErrorBanner, ProgressBar, SkeletonBlock } from '../components/UI';
import { apiRequest } from '../lib/api';

const ROLES = [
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

export const RoadmapPage: React.FC = () => {
  const [roadmaps, setRoadmaps] = useState<any[]>([]);
  const [activeId, setActiveId] = useState<number | null>(null);
  const [targetRole, setTargetRole] = useState('Full Stack Developer');
  const [weeklyHours, setWeeklyHours] = useState(10);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState('');

  const loadRoadmaps = () => {
    setLoading(true);
    apiRequest<any[]>('/api/roadmaps')
      .then((rows) => {
        setRoadmaps(rows);
        if (rows.length > 0 && !activeId) {
          setActiveId(rows[0].id);
        }
      })
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadRoadmaps();
  }, []);

  const activeRoadmap = roadmaps.find((r) => r.id === activeId) || roadmaps[0] || null;

  const handleGenerate = async (e: React.FormEvent) => {
    e.preventDefault();
    setGenerating(true);
    setError('');
    try {
      const created = await apiRequest<any>('/api/roadmap/generate', {
        method: 'POST',
        body: JSON.stringify({
          target_role: targetRole,
          weekly_hours: Number(weeklyHours),
          experience_level: 'Beginner',
          missing_skills: [],
        }),
      });
      setRoadmaps((prev) => [created, ...prev]);
      setActiveId(created.id);
    } catch (err: any) {
      setError(err.message || 'Failed to generate roadmap.');
    } finally {
      setGenerating(false);
    }
  };

  const toggleMilestone = async (milestoneId: string, currentCompleted: boolean) => {
    if (!activeRoadmap) return;
    const res = await apiRequest<any>('/api/progress', {
      method: 'PUT',
      body: JSON.stringify({
        roadmap_id: activeRoadmap.id,
        milestone_id: milestoneId,
        completed: !currentCompleted,
        hours_logged: !currentCompleted ? 1.5 : 0,
      }),
    });
    setRoadmaps((prev) =>
      prev.map((r) =>
        r.id === activeRoadmap.id
          ? { ...r, levels: res.levels, completion_percentage: res.completion_percentage }
          : r
      )
    );
  };

  const handleDelete = async (id: number) => {
    await apiRequest(`/api/roadmaps/${id}`, { method: 'DELETE' });
    const remaining = roadmaps.filter((r) => r.id !== id);
    setRoadmaps(remaining);
    setActiveId(remaining[0]?.id || null);
  };

  const exportPdf = () => {
    if (!activeRoadmap) return;
    const doc = new jsPDF();
    let y = 18;
    doc.setFontSize(18);
    doc.text(`SkillWise AI — ${activeRoadmap.title}`, 14, y);
    y += 8;
    doc.setFontSize(10);
    doc.text(
      `Target Role: ${activeRoadmap.target_role} | Weekly Hours: ${activeRoadmap.weekly_hours} hrs/wk | Total: ${activeRoadmap.total_weeks} weeks | Completion: ${activeRoadmap.completion_percentage}%`,
      14,
      y
    );
    y += 10;

    for (const lvl of activeRoadmap.levels || []) {
      if (y > 265) {
        doc.addPage();
        y = 18;
      }
      doc.setFontSize(13);
      doc.text(`${lvl.level} (${lvl.estimated_weeks} weeks) - ${lvl.subtitle}`, 14, y);
      y += 6;
      doc.setFontSize(9.5);
      for (const m of lvl.milestones || []) {
        if (y > 265) {
          doc.addPage();
          y = 18;
        }
        const status = m.completed ? '[DONE]' : '[TODO]';
        doc.text(`${status} ${m.title} (${m.duration})`, 18, y);
        y += 5;
        doc.text(`   Mini-Project: ${m.mini_project}`, 18, y);
        y += 6;
      }
      y += 4;
    }
    doc.save(`${activeRoadmap.target_role.toLowerCase().replace(/\s+/g, '-')}-roadmap.pdf`);
  };

  return (
    <DashboardLayout title="Personalized Career Roadmap">
      <div className="space-y-6">
        {/* Generator Bar */}
        <Card className="p-5">
          <form onSubmit={handleGenerate} className="flex flex-col md:flex-row gap-3 items-end">
            <div className="flex-1 w-full">
              <label className="block text-xs font-semibold uppercase text-slate-500 mb-1">Target Role</label>
              <select
                value={targetRole}
                onChange={(e) => setTargetRole(e.target.value)}
                className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-sm"
              >
                {ROLES.map((r) => <option key={r} value={r}>{r}</option>)}
              </select>
            </div>
            <div className="w-full md:w-44">
              <label className="block text-xs font-semibold uppercase text-slate-500 mb-1">Hours / Week</label>
              <input
                type="number"
                min={1}
                max={80}
                value={weeklyHours}
                onChange={(e) => setWeeklyHours(Number(e.target.value))}
                className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-sm"
              />
            </div>
            <button
              type="submit"
              disabled={generating}
              className="px-5 py-2.5 rounded-xl bg-blue-600 hover:bg-blue-700 disabled:opacity-60 text-white text-sm font-semibold inline-flex items-center gap-2 w-full md:w-auto justify-center"
            >
              <Plus className="w-4 h-4" />
              {generating ? 'Generating...' : 'Generate New Roadmap'}
            </button>
          </form>
        </Card>

        {error && <ErrorBanner message={error} />}

        {loading ? (
          <SkeletonBlock className="h-72" />
        ) : roadmaps.length === 0 ? (
          <Card className="p-10 text-center space-y-3">
            <Map className="w-10 h-10 text-teal-600 mx-auto" />
            <h3 className="font-heading font-semibold text-lg">No Career Roadmaps Yet</h3>
            <p className="text-sm text-slate-500 max-w-md mx-auto">
              Select your target career role and available weekly hours above to generate a personalized 4-level learning timeline.
            </p>
          </Card>
        ) : (
          <div className="grid lg:grid-cols-12 gap-6">
            {/* Saved Roadmaps List */}
            <div className="lg:col-span-3 space-y-2.5">
              <p className="text-xs font-semibold uppercase tracking-wider text-slate-500 px-1">Saved Roadmaps</p>
              {roadmaps.map((rm) => (
                <div
                  key={rm.id}
                  onClick={() => setActiveId(rm.id)}
                  className={`p-3.5 rounded-xl border cursor-pointer transition-all ${
                    activeRoadmap?.id === rm.id
                      ? 'border-blue-600 bg-blue-50/70 dark:bg-blue-950/40'
                      : 'border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 hover:border-slate-300'
                  }`}
                >
                  <div className="flex items-start justify-between gap-2">
                    <p className="font-semibold text-sm">{rm.target_role}</p>
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        handleDelete(rm.id);
                      }}
                      className="text-slate-400 hover:text-rose-500"
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                  </div>
                  <p className="text-xs text-slate-500 mt-1">{rm.total_weeks} wks • {rm.completion_percentage}% done</p>
                </div>
              ))}
            </div>

            {/* Interactive Visual Timeline */}
            {activeRoadmap && (
              <div className="lg:col-span-9 space-y-6">
                <Card className="p-6">
                  <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                    <div>
                      <div className="flex items-center gap-2">
                        <h2 className="font-heading text-xl font-bold">{activeRoadmap.title}</h2>
                        <Badge variant="lavender">{activeRoadmap.ai_source}</Badge>
                      </div>
                      <p className="text-xs text-slate-500 mt-1">
                        {activeRoadmap.total_weeks} weeks total • {activeRoadmap.weekly_hours} hrs/week
                      </p>
                    </div>
                    <button
                      onClick={exportPdf}
                      className="px-4 py-2 rounded-xl border border-slate-300 dark:border-slate-700 hover:bg-slate-100 dark:hover:bg-slate-800 text-sm font-semibold inline-flex items-center gap-2"
                    >
                      <Download className="w-4 h-4" /> Download PDF
                    </button>
                  </div>
                  <div className="mt-4">
                    <div className="flex justify-between text-xs font-medium mb-1.5">
                      <span>Overall Progress</span>
                      <span>{activeRoadmap.completion_percentage}%</span>
                    </div>
                    <ProgressBar value={activeRoadmap.completion_percentage} color="teal" />
                  </div>
                </Card>

                {/* Connected Levels Timeline */}
                <div className="relative pl-6 border-l-2 border-blue-200 dark:border-blue-900 space-y-8">
                  {(activeRoadmap.levels || []).map((lvl: any, lIdx: number) => (
                    <div key={lIdx} className="relative">
                      <span className="absolute -left-[33px] top-1 w-4 h-4 rounded-full bg-blue-600 border-4 border-white dark:border-slate-950" />
                      <div className="flex items-center gap-2.5 mb-3">
                        <Badge variant={lIdx === 0 ? 'blue' : lIdx === 1 ? 'teal' : lIdx === 2 ? 'lavender' : 'orange'}>
                          {lvl.level}
                        </Badge>
                        <h3 className="font-heading font-semibold text-base">{lvl.subtitle}</h3>
                        <span className="text-xs text-slate-500">({lvl.estimated_weeks} weeks)</span>
                      </div>

                      <div className="grid md:grid-cols-2 gap-4">
                        {(lvl.milestones || []).map((m: any) => (
                          <Card
                            key={m.id}
                            className={`p-4 transition-all ${
                              m.completed ? 'border-teal-400 dark:border-teal-700 bg-teal-50/30 dark:bg-teal-950/20' : ''
                            }`}
                          >
                            <div className="flex items-start justify-between gap-2">
                              <button
                                onClick={() => toggleMilestone(m.id, m.completed)}
                                className="flex items-start gap-2.5 text-left"
                              >
                                {m.completed ? (
                                  <CheckCircle2 className="w-5 h-5 text-teal-600 shrink-0 mt-0.5" />
                                ) : (
                                  <Circle className="w-5 h-5 text-slate-400 shrink-0 mt-0.5" />
                                )}
                                <div>
                                  <h4 className={`font-semibold text-sm ${m.completed ? 'line-through text-slate-500' : ''}`}>
                                    {m.title}
                                  </h4>
                                  <p className="text-xs text-slate-500">{m.duration}</p>
                                </div>
                              </button>
                            </div>

                            <div className="mt-3 space-y-2 text-xs text-slate-600 dark:text-slate-300">
                              <div className="flex flex-wrap gap-1">
                                {(m.skills || []).map((s: string) => (
                                  <Badge key={s} variant="slate">{s}</Badge>
                                ))}
                              </div>
                              {m.courses?.length > 0 && (
                                <p><strong>Courses:</strong> {m.courses.join(', ')}</p>
                              )}
                              {m.assignments?.length > 0 && (
                                <p><strong>Assignment:</strong> {m.assignments[0]}</p>
                              )}
                              <p className="p-2 rounded-lg bg-slate-50 dark:bg-slate-800/60">
                                <strong>Mini-Project:</strong> {m.mini_project}
                              </p>
                            </div>
                          </Card>
                        ))}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </DashboardLayout>
  );
};
