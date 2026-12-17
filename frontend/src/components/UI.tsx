import React from 'react';
import { AlertCircle, Info } from 'lucide-react';

export const Card: React.FC<{
  children: React.ReactNode;
  className?: string;
}> = ({ children, className = '' }) => {
  const hasCustomBg = /\bbg-/.test(className);
  const bgClasses = hasCustomBg ? '' : 'bg-white dark:bg-slate-900';
  return (
    <div
      className={`${bgClasses} border border-slate-200 dark:border-slate-800 rounded-2xl shadow-xs transition-colors ${className}`}
    >
      {children}
    </div>
  );
};

export const Badge: React.FC<{
  children: React.ReactNode;
  variant?: 'blue' | 'teal' | 'lavender' | 'orange' | 'slate' | 'red' | 'emerald';
  className?: string;
}> = ({ children, variant = 'blue', className = '' }) => {
  const styles: Record<string, string> = {
    blue: 'bg-blue-50 text-blue-700 border-blue-200 dark:bg-blue-950/60 dark:text-blue-300 dark:border-blue-800',
    teal: 'bg-teal-50 text-teal-700 border-teal-200 dark:bg-teal-950/60 dark:text-teal-300 dark:border-teal-800',
    lavender: 'bg-violet-50 text-violet-700 border-violet-200 dark:bg-violet-950/60 dark:text-violet-300 dark:border-violet-800',
    orange: 'bg-orange-50 text-orange-700 border-orange-200 dark:bg-orange-950/60 dark:text-orange-300 dark:border-orange-800',
    slate: 'bg-slate-100 text-slate-700 border-slate-200 dark:bg-slate-800 dark:text-slate-300 dark:border-slate-700',
    red: 'bg-rose-50 text-rose-700 border-rose-200 dark:bg-rose-950/60 dark:text-rose-300 dark:border-rose-800',
    emerald: 'bg-emerald-50 text-emerald-700 border-emerald-200 dark:bg-emerald-950/60 dark:text-emerald-300 dark:border-emerald-800',
  };
  return (
    <span
      className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${styles[variant]} ${className}`}
    >
      {children}
    </span>
  );
};

export const ProgressBar: React.FC<{
  value: number;
  color?: 'blue' | 'teal' | 'lavender' | 'orange';
  height?: string;
}> = ({ value, color = 'blue', height = 'h-2.5' }) => {
  const clamped = Math.max(0, Math.min(100, value));
  const barColors: Record<string, string> = {
    blue: 'bg-blue-600',
    teal: 'bg-teal-600',
    lavender: 'bg-violet-600',
    orange: 'bg-orange-500',
  };
  return (
    <div className={`w-full bg-slate-100 dark:bg-slate-800 rounded-full overflow-hidden ${height}`}>
      <div
        className={`${barColors[color]} ${height} rounded-full transition-all duration-500`}
        style={{ width: `${clamped}%` }}
      />
    </div>
  );
};

export const SkeletonBlock: React.FC<{ className?: string }> = ({ className = 'h-24 w-full' }) => (
  <div className={`animate-pulse bg-slate-200 dark:bg-slate-800 rounded-xl ${className}`} />
);

export const ConfigNotice: React.FC<{ title: string; message: string }> = ({ title, message }) => (
  <div className="flex items-start gap-3 p-4 rounded-xl bg-orange-50 dark:bg-orange-950/40 border border-orange-200 dark:border-orange-800 text-orange-900 dark:text-orange-200">
    <Info className="w-5 h-5 text-orange-500 shrink-0 mt-0.5" />
    <div className="text-sm">
      <p className="font-semibold">{title}</p>
      <p className="mt-0.5 text-orange-800 dark:text-orange-300">{message}</p>
    </div>
  </div>
);

export const ErrorBanner: React.FC<{ message: string }> = ({ message }) => (
  <div className="flex items-center gap-2.5 p-3.5 rounded-xl bg-rose-50 dark:bg-rose-950/40 border border-rose-200 dark:border-rose-800 text-rose-800 dark:text-rose-200 text-sm">
    <AlertCircle className="w-4 h-4 text-rose-600 shrink-0" />
    <span>{message}</span>
  </div>
);
