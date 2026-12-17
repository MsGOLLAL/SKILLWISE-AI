import React, { useEffect, useState } from 'react';
import { CheckCircle2, Moon, Sun, XCircle } from 'lucide-react';
import { DashboardLayout } from '../components/DashboardLayout';
import { Badge, Card, ErrorBanner } from '../components/UI';
import { apiRequest } from '../lib/api';
import { useTheme } from '../context/ThemeContext';

export const ProfilePage: React.FC = () => {
  const [profile, setProfile] = useState<any>(null);
  const [savedMsg, setSavedMsg] = useState('');
  const [error, setError] = useState('');

  useEffect(() => {
    apiRequest<any>('/api/profile')
      .then(setProfile)
      .catch((err) => setError(err.message));
  }, []);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSavedMsg('');
    setError('');
    try {
      const updated = await apiRequest<any>('/api/profile', {
        method: 'PUT',
        body: JSON.stringify({
          full_name: profile.full_name,
          education: profile.education,
          experience_level: profile.experience_level,
          desired_role: profile.desired_role,
          weekly_hours: Number(profile.weekly_hours),
          weekly_goal_hours: Number(profile.weekly_goal_hours),
          bio: profile.bio,
        }),
      });
      setProfile(updated);
      setSavedMsg('Profile saved successfully.');
    } catch (err: any) {
      setError(err.message);
    }
  };

  return (
    <DashboardLayout title="My Profile">
      {error && <div className="mb-4"><ErrorBanner message={error} /></div>}
      {profile && (
        <Card className="p-6 max-w-2xl">
          <h2 className="font-heading font-semibold text-lg mb-4">Personal & Career Preferences</h2>
          {savedMsg && (
            <div className="mb-4 p-3 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-800 text-sm">
              {savedMsg}
            </div>
          )}
          <form onSubmit={handleSave} className="space-y-4">
            <div className="grid sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-semibold uppercase text-slate-500 mb-1">Full Name</label>
                <input
                  type="text"
                  value={profile.full_name}
                  onChange={(e) => setProfile({ ...profile, full_name: e.target.value })}
                  className="w-full px-3.5 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-sm"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold uppercase text-slate-500 mb-1">Email</label>
                <input
                  type="email"
                  disabled
                  value={profile.email}
                  className="w-full px-3.5 py-2 rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-100 dark:bg-slate-800 text-sm text-slate-500"
                />
              </div>
            </div>

            <div className="grid sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-semibold uppercase text-slate-500 mb-1">Education</label>
                <input
                  type="text"
                  value={profile.education}
                  onChange={(e) => setProfile({ ...profile, education: e.target.value })}
                  className="w-full px-3.5 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-sm"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold uppercase text-slate-500 mb-1">Experience Level</label>
                <select
                  value={profile.experience_level}
                  onChange={(e) => setProfile({ ...profile, experience_level: e.target.value })}
                  className="w-full px-3.5 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-sm"
                >
                  <option>Beginner</option>
                  <option>Intermediate</option>
                  <option>Advanced</option>
                </select>
              </div>
            </div>

            <div className="grid sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-semibold uppercase text-slate-500 mb-1">Desired Career Role</label>
                <input
                  type="text"
                  value={profile.desired_role}
                  onChange={(e) => setProfile({ ...profile, desired_role: e.target.value })}
                  className="w-full px-3.5 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-sm"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold uppercase text-slate-500 mb-1">Weekly Goal (Hours)</label>
                <input
                  type="number"
                  min={1}
                  max={80}
                  value={profile.weekly_goal_hours}
                  onChange={(e) => setProfile({ ...profile, weekly_goal_hours: Number(e.target.value), weekly_hours: Number(e.target.value) })}
                  className="w-full px-3.5 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-sm"
                />
              </div>
            </div>

            <div>
              <label className="block text-xs font-semibold uppercase text-slate-500 mb-1">Bio / Career Summary</label>
              <textarea
                rows={3}
                value={profile.bio}
                onChange={(e) => setProfile({ ...profile, bio: e.target.value })}
                className="w-full px-3.5 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-sm"
              />
            </div>

            <button
              type="submit"
              className="px-5 py-2.5 rounded-xl bg-blue-600 hover:bg-blue-700 text-white text-sm font-semibold"
            >
              Save Profile
            </button>
          </form>
        </Card>
      )}
    </DashboardLayout>
  );
};

export const SettingsPage: React.FC = () => {
  const { darkMode, toggleDarkMode } = useTheme();
  const [status, setStatus] = useState<any>(null);

  useEffect(() => {
    apiRequest<any>('/api/config/status').then(setStatus).catch(() => {});
  }, []);

  const StatusRow = ({ label, active }: { label: string; active: boolean }) => (
    <div className="flex items-center justify-between p-3 rounded-xl border border-slate-200 dark:border-slate-800">
      <span className="text-sm font-medium">{label}</span>
      {active ? (
        <Badge variant="emerald" className="gap-1"><CheckCircle2 className="w-3.5 h-3.5" /> Connected</Badge>
      ) : (
        <Badge variant="orange" className="gap-1"><XCircle className="w-3.5 h-3.5" /> Not Configured</Badge>
      )}
    </div>
  );

  return (
    <DashboardLayout title="Settings & API Status">
      <div className="max-w-2xl space-y-6">
        <Card className="p-6 flex items-center justify-between">
          <div>
            <h2 className="font-heading font-semibold text-base">Appearance</h2>
            <p className="text-xs text-slate-500">Switch between Light and Dark mode.</p>
          </div>
          <button
            onClick={toggleDarkMode}
            className="px-4 py-2 rounded-xl border border-slate-300 dark:border-slate-700 text-sm font-semibold inline-flex items-center gap-2"
          >
            {darkMode ? <><Sun className="w-4 h-4 text-orange-400" /> Light Mode</> : <><Moon className="w-4 h-4" /> Dark Mode</>}
          </button>
        </Card>

        <Card className="p-6 space-y-3">
          <div>
            <h2 className="font-heading font-semibold text-base">External API Integration Status</h2>
            <p className="text-xs text-slate-500 mt-0.5">
              API keys are securely stored in <code>backend/.env</code> and never exposed to the browser.
            </p>
          </div>
          {status && (
            <div className="space-y-2 pt-2">
              <StatusRow label="Google Gemini AI" active={status.ai_configured} />
              <StatusRow label="ESCO Occupational API (Public)" active={status.esco_api} />
              <StatusRow label="GitHub REST API" active={status.github_configured} />
            </div>
          )}
        </Card>
      </div>
    </DashboardLayout>
  );
};
