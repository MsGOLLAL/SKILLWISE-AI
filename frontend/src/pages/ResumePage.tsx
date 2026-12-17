import React, { useEffect, useState } from 'react';
import { FileText, Upload, CheckCircle2, AlertTriangle } from 'lucide-react';
import { DashboardLayout } from '../components/DashboardLayout';
import { Badge, Card, ErrorBanner, ProgressBar } from '../components/UI';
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

export const ResumePage: React.FC = () => {
  const [file, setFile] = useState<File | null>(null);
  const [targetRole, setTargetRole] = useState('Full Stack Developer');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState<any>(null);
  const [history, setHistory] = useState<any[]>([]);

  useEffect(() => {
    apiRequest<any[]>('/api/resume/history').then(setHistory).catch(() => {});
  }, []);

  const handleAnalyze = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) {
      setError('Please select a PDF resume file.');
      return;
    }
    setError('');
    setLoading(true);
    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('target_role', targetRole);
      const res = await apiRequest<any>('/api/resume/analyze', {
        method: 'POST',
        body: formData,
      });
      setResult(res);
      setHistory((prev) => [res, ...prev]);
    } catch (err: any) {
      setError(err.message || 'Resume analysis failed.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <DashboardLayout title="PDF Resume Analyzer">
      <div className="grid lg:grid-cols-12 gap-6">
        <Card className="lg:col-span-5 p-6 h-fit space-y-5">
          <div>
            <h2 className="font-heading font-semibold text-lg">Upload Your Resume (PDF)</h2>
            <p className="text-xs text-slate-500 mt-1">
              We extract your skills, education, projects, and certifications securely on the server (max 5 MB).
            </p>
          </div>

          {error && <ErrorBanner message={error} />}

          <form onSubmit={handleAnalyze} className="space-y-4">
            <div>
              <label className="block text-xs font-semibold uppercase text-slate-500 mb-1">Target Career Role</label>
              <select
                value={targetRole}
                onChange={(e) => setTargetRole(e.target.value)}
                className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-sm"
              >
                {ROLES.map((r) => <option key={r} value={r}>{r}</option>)}
              </select>
            </div>

            <label className="flex flex-col items-center justify-center p-6 border-2 border-dashed border-slate-300 dark:border-slate-700 rounded-2xl cursor-pointer hover:border-blue-500 transition-colors">
              <Upload className="w-8 h-8 text-blue-600 mb-2" />
              <span className="text-sm font-medium">{file ? file.name : 'Click to choose PDF file'}</span>
              <span className="text-xs text-slate-500 mt-1">PDF only, up to 5 MB</span>
              <input
                type="file"
                accept=".pdf,application/pdf"
                onChange={(e) => setFile(e.target.files?.[0] || null)}
                className="hidden"
              />
            </label>

            <button
              type="submit"
              disabled={loading}
              className="w-full py-2.5 rounded-xl bg-blue-600 hover:bg-blue-700 disabled:opacity-60 text-white font-semibold text-sm"
            >
              {loading ? 'Extracting & Analyzing...' : 'Analyze Resume'}
            </button>
          </form>

          {history.length > 0 && (
            <div className="pt-4 border-t border-slate-200 dark:border-slate-800">
              <p className="text-xs font-semibold uppercase text-slate-500 mb-2">Recent Scans</p>
              <div className="space-y-2">
                {history.slice(0, 4).map((h) => (
                  <div key={h.id} className="flex items-center justify-between text-xs p-2.5 rounded-xl bg-slate-50 dark:bg-slate-800/60">
                    <span className="truncate max-w-[180px] font-medium">{h.filename}</span>
                    <Badge variant="teal">{h.match_score}% Match</Badge>
                  </div>
                ))}
              </div>
            </div>
          )}
        </Card>

        <div className="lg:col-span-7 space-y-5">
          {!result ? (
            <Card className="p-10 text-center space-y-3">
              <FileText className="w-10 h-10 text-violet-600 mx-auto" />
              <h3 className="font-heading font-semibold text-lg">Resume-to-Role Match Insights</h3>
              <p className="text-sm text-slate-500 max-w-md mx-auto">
                Upload your PDF resume to discover your ATS keyword match score, missing role keywords, and tailored project suggestions.
              </p>
            </Card>
          ) : (
            <>
              <Card className="p-6">
                <div className="flex items-center justify-between mb-3">
                  <div>
                    <Badge variant="blue">{result.target_role}</Badge>
                    <h3 className="font-heading text-2xl font-bold mt-2">
                      {result.match_score}% Resume Match Score
                    </h3>
                  </div>
                </div>
                <ProgressBar value={result.match_score} color="teal" />
              </Card>

              <div className="grid sm:grid-cols-2 gap-4">
                <Card className="p-5">
                  <h4 className="font-semibold text-sm flex items-center gap-1.5 mb-3">
                    <CheckCircle2 className="w-4 h-4 text-teal-600" /> Extracted Skills ({result.extracted_data.technical_skills.length})
                  </h4>
                  <div className="flex flex-wrap gap-1.5">
                    {result.extracted_data.technical_skills.map((s: string) => (
                      <Badge key={s} variant="teal">{s}</Badge>
                    ))}
                  </div>
                </Card>

                <Card className="p-5">
                  <h4 className="font-semibold text-sm flex items-center gap-1.5 mb-3">
                    <AlertTriangle className="w-4 h-4 text-orange-500" /> Missing Keywords ({result.missing_keywords.length})
                  </h4>
                  <div className="flex flex-wrap gap-1.5">
                    {result.missing_keywords.map((k: string) => (
                      <Badge key={k} variant="orange">{k}</Badge>
                    ))}
                  </div>
                </Card>
              </div>

              <Card className="p-5 space-y-4">
                <div>
                  <h4 className="font-semibold text-sm mb-1.5">Resume Improvement Recommendations</h4>
                  <ul className="list-disc list-inside text-xs text-slate-600 dark:text-slate-300 space-y-1">
                    {result.resume_recommendations.map((rec: string, i: number) => <li key={i}>{rec}</li>)}
                  </ul>
                </div>
                <div>
                  <h4 className="font-semibold text-sm mb-1.5">Recommended Portfolio Projects</h4>
                  <ul className="list-disc list-inside text-xs text-slate-600 dark:text-slate-300 space-y-1">
                    {result.project_suggestions.map((p: string, i: number) => <li key={i}>{p}</li>)}
                  </ul>
                </div>
              </Card>
            </>
          )}
        </div>
      </div>
    </DashboardLayout>
  );
};
