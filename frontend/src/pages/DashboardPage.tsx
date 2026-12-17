import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  AlertTriangle,
  ArrowRight,
  Award,
  CheckCircle2,
  Clock,
  Map,
  Target,
  TrendingUp,
} from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { DashboardLayout } from '../components/DashboardLayout';
import { Badge, Card, ErrorBanner, ProgressBar, SkeletonBlock } from '../components/UI';
import { apiRequest } from '../lib/api';

interface DashboardSummary {
  user: {
    full_name: string;
    desired_role: string;
    experience_level: string;
  };
  metrics: {
    readiness_score: number;
    technical_proficiency: number;
    soft_skill_proficiency: number;
    missing_skills_count: number;
    roadmap_completion: number;
    weekly_goal_hours: number;
    completed_hours_this_week: number;
    saved_resources_count: number;
    resumes_analyzed_count: number;
  };
  skill_comparison: Array<{
    name: string;
    category: string;
    current_proficiency: number;
    required_proficiency: number;
  }>;
  recommended_actions: Array<{
    title: string;
    priority: string;
    action: string;
  }>;
  recent_analyses: Array<{
    id: number;
    target_role: string;
    readiness_score: number;
    missing_count: number;
    created_at: string;
  }>;
  active_roadmap: {
    id: number;
    title: string;
    completion_percentage: number;
    total_weeks: number;
  } | null;
}

export const DashboardPage: React.FC = () => {
  const [data, setData] = useState<DashboardSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    apiRequest<DashboardSummary>('/api/dashboard/summary')
      .then(setData)
      .catch((err) => setError(err.message || 'Failed to load dashboard.'))
      .finally(() => setLoading(false));
  }, []);

  return (
    <DashboardLayout title="Personal Dashboard">
      {loading ? (
        <div className="space-y-6">
          <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
            {[1, 2, 3, 4].map((i) => <SkeletonBlock key={i} className="h-28" />)}
          </div>
          <SkeletonBlock className="h-80" />
        </div>
      ) : error ? (
        <ErrorBanner message={error} />
      ) : data ? (
        <div className="space-y-6">
          {/* Welcome Banner */}
          <div className="p-6 rounded-2xl shadow-sm bg-gradient-to-r from-blue-600 to-indigo-600 text-white">
            <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
              <div>
                <p className="text-blue-100 text-sm font-medium">Welcome back, {data.user.full_name}</p>
                <h2 className="font-heading text-2xl font-bold mt-1">
                  Target Role: {data.user.desired_role}
                </h2>
                <p className="text-blue-100 text-sm mt-1">
                  Experience Level: {data.user.experience_level} • Keep building momentum toward your career goal.
                </p>
              </div>
              <div className="flex flex-wrap gap-2.5">
                <Link
                  to="/analyzer"
                  className="px-4 py-2.5 rounded-xl bg-white text-blue-700 font-semibold text-sm hover:bg-blue-50 transition-colors inline-flex items-center gap-1.5"
                >
                  <Target className="w-4 h-4" /> Run Skill Analysis
                </Link>
                <Link
                  to="/roadmap"
                  className="px-4 py-2.5 rounded-xl bg-teal-500 hover:bg-teal-600 text-white font-semibold text-sm transition-colors inline-flex items-center gap-1.5"
                >
                  <Map className="w-4 h-4" /> View Roadmap
                </Link>
              </div>
            </div>
          </div>

          {/* Top KPI Cards */}
          <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <Card className="p-5">
              <div className="flex items-center justify-between">
                <span className="text-sm text-slate-500 dark:text-slate-400">Career Readiness</span>
                <Award className="w-5 h-5 text-blue-600" />
              </div>
              <p className="font-heading text-3xl font-bold mt-2">{data.metrics.readiness_score}%</p>
              <div className="mt-3"><ProgressBar value={data.metrics.readiness_score} color="blue" /></div>
            </Card>

            <Card className="p-5">
              <div className="flex items-center justify-between">
                <span className="text-sm text-slate-500 dark:text-slate-400">Technical / Soft Avg</span>
                <TrendingUp className="w-5 h-5 text-teal-600" />
              </div>
              <p className="font-heading text-3xl font-bold mt-2">{data.metrics.technical_proficiency}%</p>
              <p className="text-xs text-slate-500 mt-2">
                Soft Skills: <span className="font-semibold text-slate-700 dark:text-slate-300">{data.metrics.soft_skill_proficiency}%</span>
              </p>
            </Card>

            <Card className="p-5">
              <div className="flex items-center justify-between">
                <span className="text-sm text-slate-500 dark:text-slate-400">Missing Skills</span>
                <AlertTriangle className="w-5 h-5 text-orange-500" />
              </div>
              <p className="font-heading text-3xl font-bold mt-2">{data.metrics.missing_skills_count}</p>
              <Link to="/analyzer" className="text-xs text-blue-600 hover:underline inline-flex items-center gap-1 mt-2">
                Inspect gaps <ArrowRight className="w-3 h-3" />
              </Link>
            </Card>

            <Card className="p-5">
              <div className="flex items-center justify-between">
                <span className="text-sm text-slate-500 dark:text-slate-400">Roadmap Completion</span>
                <CheckCircle2 className="w-5 h-5 text-violet-600" />
              </div>
              <p className="font-heading text-3xl font-bold mt-2">{data.metrics.roadmap_completion}%</p>
              <div className="mt-3"><ProgressBar value={data.metrics.roadmap_completion} color="lavender" /></div>
            </Card>
          </div>

          {/* Chart + Weekly Goals */}
          <div className="grid lg:grid-cols-12 gap-6">
            <Card className="lg:col-span-8 p-6">
              <div className="flex items-center justify-between mb-4">
                <div>
                  <h3 className="font-heading font-semibold text-lg">Technical & Soft Skill Proficiency</h3>
                  <p className="text-xs text-slate-500">Current proficiency vs. target role requirement</p>
                </div>
                <Badge variant="blue">{data.user.desired_role}</Badge>
              </div>
              <div className="h-72 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={data.skill_comparison.slice(0, 8)} margin={{ top: 10, right: 10, left: -15, bottom: 20 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                    <XAxis dataKey="name" tick={{ fontSize: 11 }} interval={0} angle={-15} textAnchor="end" height={55} />
                    <YAxis domain={[0, 100]} tick={{ fontSize: 11 }} />
                    <Tooltip />
                    <Legend />
                    <Bar dataKey="current_proficiency" name="Current (%)" fill="#2563EB" radius={[4, 4, 0, 0]} />
                    <Bar dataKey="required_proficiency" name="Required (%)" fill="#0D9488" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </Card>

            <Card className="lg:col-span-4 p-6 flex flex-col justify-between space-y-5">
              <div>
                <div className="flex items-center justify-between">
                  <h3 className="font-heading font-semibold text-lg">Weekly Learning Goal</h3>
                  <Clock className="w-5 h-5 text-orange-500" />
                </div>
                <p className="text-3xl font-heading font-bold mt-3">
                  {data.metrics.completed_hours_this_week}{' '}
                  <span className="text-base font-normal text-slate-500">/ {data.metrics.weekly_goal_hours} hrs</span>
                </p>
                <div className="mt-3">
                  <ProgressBar
                    value={(data.metrics.completed_hours_this_week / Math.max(1, data.metrics.weekly_goal_hours)) * 100}
                    color="orange"
                  />
                </div>
              </div>

              <div className="pt-4 border-t border-slate-200 dark:border-slate-800 space-y-2.5 text-sm">
                <div className="flex justify-between">
                  <span className="text-slate-500">Saved Resources</span>
                  <span className="font-semibold">{data.metrics.saved_resources_count}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-500">Resumes Analyzed</span>
                  <span className="font-semibold">{data.metrics.resumes_analyzed_count}</span>
                </div>
              </div>

              {data.active_roadmap ? (
                <Link
                  to="/roadmap"
                  className="block text-center py-2.5 px-3 rounded-xl bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-800 dark:text-slate-100 text-sm font-semibold transition-colors"
                >
                  Continue: {data.active_roadmap.title}
                </Link>
              ) : (
                <Link
                  to="/roadmap"
                  className="block text-center py-2.5 rounded-xl bg-teal-600 hover:bg-teal-700 text-white text-sm font-semibold transition-colors"
                >
                  Generate Your First Roadmap
                </Link>
              )}
            </Card>
          </div>

          {/* Recommendations & Recent Analysis History */}
          <div className="grid lg:grid-cols-2 gap-6">
            <Card className="p-6">
              <h3 className="font-heading font-semibold text-lg mb-4">Recommended Next Steps</h3>
              {data.recommended_actions.length > 0 ? (
                <div className="space-y-3">
                  {data.recommended_actions.map((rec, idx) => (
                    <div key={idx} className="p-3.5 rounded-xl bg-slate-50 dark:bg-slate-800/60 border border-slate-200 dark:border-slate-700">
                      <div className="flex items-center justify-between">
                        <p className="font-semibold text-sm">{rec.title}</p>
                        <Badge variant={rec.priority === 'High' ? 'orange' : 'blue'}>{rec.priority}</Badge>
                      </div>
                      <p className="text-xs text-slate-600 dark:text-slate-400 mt-1">{rec.action}</p>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-sm text-slate-500">
                  Run a <Link to="/analyzer" className="text-blue-600 underline">Skill Gap Analysis</Link> to get tailored course and skill recommendations.
                </p>
              )}
            </Card>

            <Card className="p-6">
              <h3 className="font-heading font-semibold text-lg mb-4">Recent Analysis History</h3>
              {data.recent_analyses.length > 0 ? (
                <div className="space-y-2.5">
                  {data.recent_analyses.map((item) => (
                    <div key={item.id} className="flex items-center justify-between p-3 rounded-xl border border-slate-200 dark:border-slate-800">
                      <div>
                        <p className="font-medium text-sm">{item.target_role}</p>
                        <p className="text-xs text-slate-500">
                          {new Date(item.created_at).toLocaleDateString()} • {item.missing_count} missing skills
                        </p>
                      </div>
                      <Badge variant="teal">{item.readiness_score}% Ready</Badge>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-sm text-slate-500">No saved analyses yet. Run your first skill gap check!</p>
              )}
            </Card>
          </div>
        </div>
      ) : null}
    </DashboardLayout>
  );
};
