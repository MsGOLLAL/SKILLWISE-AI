import React, { useEffect, useState } from 'react';
import { Line, LineChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { DashboardLayout } from '../components/DashboardLayout';
import { Badge, Card, ProgressBar, SkeletonBlock } from '../components/UI';
import { apiRequest } from '../lib/api';

export const ProgressPage: React.FC = () => {
  const [analyses, setAnalyses] = useState<any[]>([]);
  const [roadmaps, setRoadmaps] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      apiRequest<any[]>('/api/skills/history'),
      apiRequest<any[]>('/api/roadmaps'),
    ])
      .then(([a, r]) => {
        setAnalyses(a);
        setRoadmaps(r);
      })
      .finally(() => setLoading(false));
  }, []);

  const chartData = [...analyses]
    .reverse()
    .map((a, idx) => ({
      name: `#${idx + 1} ${a.target_role.split(' ')[0]}`,
      score: a.readiness_score,
    }));

  return (
    <DashboardLayout title="My Progress">
      {loading ? (
        <SkeletonBlock className="h-72" />
      ) : (
        <div className="space-y-6">
          <Card className="p-6">
            <h2 className="font-heading font-semibold text-lg mb-4">Readiness Score Trend</h2>
            {chartData.length === 0 ? (
              <p className="text-sm text-slate-500">Run skill gap analyses over time to track your readiness progression.</p>
            ) : (
              <div className="h-64 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={chartData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                    <YAxis domain={[0, 100]} tick={{ fontSize: 11 }} />
                    <Tooltip />
                    <Line type="monotone" dataKey="score" stroke="#2563EB" strokeWidth={2.5} dot={{ r: 4 }} />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            )}
          </Card>

          <div className="grid md:grid-cols-2 gap-6">
            <Card className="p-6 space-y-3">
              <h3 className="font-heading font-semibold text-base">Roadmap Progress</h3>
              {roadmaps.length === 0 ? (
                <p className="text-sm text-slate-500">No roadmaps created yet.</p>
              ) : (
                roadmaps.map((r) => (
                  <div key={r.id} className="space-y-1.5 p-3 rounded-xl border border-slate-200 dark:border-slate-800">
                    <div className="flex justify-between text-sm font-medium">
                      <span>{r.title}</span>
                      <span>{r.completion_percentage}%</span>
                    </div>
                    <ProgressBar value={r.completion_percentage} color="teal" />
                  </div>
                ))
              )}
            </Card>

            <Card className="p-6 space-y-3">
              <h3 className="font-heading font-semibold text-base">Skill Analysis History</h3>
              {analyses.length === 0 ? (
                <p className="text-sm text-slate-500">No analyses recorded yet.</p>
              ) : (
                analyses.map((a) => (
                  <div key={a.id} className="flex items-center justify-between p-3 rounded-xl border border-slate-200 dark:border-slate-800">
                    <div>
                      <p className="text-sm font-medium">{a.target_role}</p>
                      <p className="text-xs text-slate-500">{new Date(a.created_at).toLocaleString()}</p>
                    </div>
                    <Badge variant="blue">{a.readiness_score}%</Badge>
                  </div>
                ))
              )}
            </Card>
          </div>
        </div>
      )}
    </DashboardLayout>
  );
};
