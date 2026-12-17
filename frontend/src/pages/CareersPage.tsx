import React, { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { ArrowRight, ExternalLink, Search, X } from 'lucide-react';
import { DashboardLayout } from '../components/DashboardLayout';
import { Badge, Card, SkeletonBlock } from '../components/UI';
import { apiRequest } from '../lib/api';
import { useAuth } from '../context/AuthContext';
import { Logo } from '../components/Logo';

export const CareersPage: React.FC = () => {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [careers, setCareers] = useState<any[]>([]);
  const [search, setSearch] = useState('');
  const [domain, setDomain] = useState('');
  const [loading, setLoading] = useState(true);
  const [selected, setSelected] = useState<any>(null);
  const [detailLoading, setDetailLoading] = useState(false);

  const fetchCareers = () => {
    setLoading(true);
    const params = new URLSearchParams();
    if (search) params.set('search', search);
    if (domain) params.set('domain', domain);
    apiRequest<{ careers: any[] }>(`/api/careers?${params.toString()}`)
      .then((res) => setCareers(res.careers))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    fetchCareers();
  }, [domain]);

  const openDetail = async (slug: string) => {
    setDetailLoading(true);
    try {
      const detail = await apiRequest<any>(`/api/careers/${slug}`);
      setSelected(detail);
    } finally {
      setDetailLoading(false);
    }
  };

  const content = (
    <div className="space-y-6">
      <Card className="p-4 flex flex-col sm:flex-row gap-3 items-center justify-between">
        <div className="relative flex-1 w-full">
          <Search className="w-4 h-4 text-slate-400 absolute left-3.5 top-3" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && fetchCareers()}
            placeholder="Search roles or skills (e.g. Python, Cloud, UI/UX)..."
            className="w-full pl-10 pr-4 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-sm"
          />
        </div>
        <select
          value={domain}
          onChange={(e) => setDomain(e.target.value)}
          className="px-3.5 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-sm w-full sm:w-52"
        >
          <option value="">All Domains</option>
          <option value="Software Engineering">Software Engineering</option>
          <option value="Data & AI">Data & AI</option>
          <option value="Cloud & Infrastructure">Cloud & Infrastructure</option>
          <option value="Security">Security</option>
          <option value="Design & Product">Design & Product</option>
          <option value="Business & Product">Business & Product</option>
        </select>
        <button
          onClick={fetchCareers}
          className="px-4 py-2 rounded-xl bg-blue-600 hover:bg-blue-700 text-white text-sm font-semibold w-full sm:w-auto"
        >
          Search
        </button>
      </Card>

      {loading ? (
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-5">
          {[1, 2, 3, 4, 5, 6].map((i) => <SkeletonBlock key={i} className="h-56" />)}
        </div>
      ) : (
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-5">
          {careers.map((c) => (
            <Card key={c.slug} className="p-5 flex flex-col justify-between hover:border-blue-400 transition-colors">
              <div>
                <div className="flex items-center justify-between gap-2">
                  <Badge variant="teal">{c.domain}</Badge>
                  <span className="text-xs font-medium text-slate-500">{c.salary_range}</span>
                </div>
                <h3 className="font-heading font-bold text-lg mt-3">{c.title}</h3>
                <p className="text-xs text-slate-600 dark:text-slate-400 mt-1.5 line-clamp-3">{c.description}</p>
                <div className="flex flex-wrap gap-1.5 mt-3">
                  {c.technical_skills.slice(0, 4).map((s: any) => (
                    <span key={s.name} className="px-2 py-0.5 rounded-md bg-slate-100 dark:bg-slate-800 text-[11px] font-medium">
                      {s.name}
                    </span>
                  ))}
                </div>
              </div>
              <div className="pt-4 mt-4 border-t border-slate-200 dark:border-slate-800 flex items-center justify-between">
                <span className="text-xs text-slate-500">Demand: <strong>{c.demand_level}</strong></span>
                <button
                  onClick={() => openDetail(c.slug)}
                  className="text-sm font-semibold text-blue-600 hover:underline inline-flex items-center gap-1"
                >
                  Explore Career <ArrowRight className="w-3.5 h-3.5" />
                </button>
              </div>
            </Card>
          ))}
        </div>
      )}

      {/* Detail Modal */}
      {(selected || detailLoading) && (
        <div className="fixed inset-0 z-50 bg-slate-900/50 flex items-center justify-center p-4">
          <Card className="w-full max-w-2xl max-h-[85vh] overflow-y-auto p-6 relative">
            <button
              onClick={() => setSelected(null)}
              className="absolute right-4 top-4 p-1.5 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-800"
            >
              <X className="w-5 h-5" />
            </button>
            {detailLoading && !selected ? (
              <SkeletonBlock className="h-64" />
            ) : selected ? (
              <div className="space-y-5">
                <div>
                  <Badge variant="teal">{selected.domain}</Badge>
                  <h2 className="font-heading text-2xl font-bold mt-2">{selected.title}</h2>
                  <p className="text-sm text-slate-600 dark:text-slate-300 mt-1">{selected.description}</p>
                </div>

                <div className="grid sm:grid-cols-2 gap-4">
                  <div>
                    <h4 className="font-semibold text-sm mb-2">Required Technical Skills</h4>
                    <div className="space-y-1.5">
                      {selected.technical_skills.map((s: any) => (
                        <div key={s.name} className="flex items-center justify-between text-xs p-2 rounded-lg bg-slate-50 dark:bg-slate-800/60">
                          <span>{s.name}</span>
                          <Badge variant={s.importance === 'High' ? 'red' : 'blue'}>{s.importance}</Badge>
                        </div>
                      ))}
                    </div>
                  </div>
                  <div className="space-y-4">
                    <div>
                      <h4 className="font-semibold text-sm mb-2">Required Soft Skills</h4>
                      <div className="flex flex-wrap gap-1.5">
                        {selected.soft_skills.map((s: any) => (
                          <Badge key={s.name} variant="lavender">{s.name}</Badge>
                        ))}
                      </div>
                    </div>
                    <div>
                      <h4 className="font-semibold text-sm mb-2">Recommended Tools</h4>
                      <div className="flex flex-wrap gap-1.5">
                        {selected.tools.map((t: string) => (
                          <Badge key={t} variant="slate">{t}</Badge>
                        ))}
                      </div>
                    </div>
                    <div>
                      <h4 className="font-semibold text-sm mb-2">Career Progression</h4>
                      <ol className="text-xs space-y-1 text-slate-600 dark:text-slate-400 list-decimal list-inside">
                        {selected.progression.map((p: string) => <li key={p}>{p}</li>)}
                      </ol>
                    </div>
                  </div>
                </div>

                {/* Live ESCO API Section */}
                {selected.esco_data && (
                  <div className="p-4 rounded-xl bg-blue-50/70 dark:bg-blue-950/30 border border-blue-200 dark:border-blue-800">
                    <p className="text-xs font-semibold uppercase tracking-wider text-blue-700 dark:text-blue-300">
                      Occupational Taxonomy (ESCO API)
                    </p>
                    {selected.esco_data.results?.length > 0 ? (
                      <div className="mt-2 space-y-1.5">
                        {selected.esco_data.results.map((r: any, i: number) => (
                          <a
                            key={i}
                            href={r.uri}
                            target="_blank"
                            rel="noreferrer"
                            className="flex items-center justify-between text-xs text-blue-700 dark:text-blue-300 hover:underline"
                          >
                            <span>{r.title}</span>
                            <ExternalLink className="w-3.5 h-3.5" />
                          </a>
                        ))}
                      </div>
                    ) : (
                      <p className="text-xs text-slate-500 mt-1">
                        {selected.esco_data.error || 'No live ESCO matches returned for this query.'}
                      </p>
                    )}
                  </div>
                )}

                <div className="flex flex-wrap gap-3 pt-2">
                  <button
                    onClick={() => navigate(user ? `/analyzer?role=${encodeURIComponent(selected.title)}` : '/register')}
                    className="px-4 py-2.5 rounded-xl bg-blue-600 hover:bg-blue-700 text-white text-sm font-semibold"
                  >
                    Analyze My Skills for This Role
                  </button>
                </div>
              </div>
            ) : null}
          </Card>
        </div>
      )}
    </div>
  );

  if (user) {
    return <DashboardLayout title="Career Explorer">{content}</DashboardLayout>;
  }

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-slate-950">
      <header className="h-16 bg-white dark:bg-slate-900 border-b border-slate-200 dark:border-slate-800 px-6 flex items-center justify-between">
        <Link to="/"><Logo size="sm" /></Link>
        <div className="flex gap-3">
          <Link to="/login" className="px-4 py-2 text-sm font-medium">Log In</Link>
          <Link to="/register" className="px-4 py-2 rounded-xl bg-blue-600 text-white text-sm font-semibold">Get Started</Link>
        </div>
      </header>
      <main className="max-w-7xl mx-auto p-6">{content}</main>
    </div>
  );
};
