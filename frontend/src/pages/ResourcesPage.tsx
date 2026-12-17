import React, { useEffect, useState } from 'react';
import { Bookmark, BookmarkCheck, ExternalLink, Github, Search, Trash2, Youtube } from 'lucide-react';
import { DashboardLayout } from '../components/DashboardLayout';
import { Badge, Card, ConfigNotice, SkeletonBlock } from '../components/UI';
import { apiRequest } from '../lib/api';

export const ResourcesPage: React.FC = () => {
  const [query, setQuery] = useState('Full Stack Developer');
  const [data, setData] = useState<any>(null);
  const [saved, setSaved] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  const fetchResources = (q = query) => {
    setLoading(true);
    apiRequest<any>(`/api/resources?query=${encodeURIComponent(q)}`)
      .then(setData)
      .finally(() => setLoading(false));
  };

  const fetchSaved = () => {
    apiRequest<any[]>('/api/resources/saved').then(setSaved).catch(() => {});
  };

  useEffect(() => {
    fetchResources();
    fetchSaved();
  }, []);

  const handleSave = async (item: any, source: string) => {
    await apiRequest('/api/resources/save', {
      method: 'POST',
      body: JSON.stringify({
        title: item.title,
        url: item.url,
        source,
        category: query,
        description: item.description || '',
      }),
    });
    fetchSaved();
  };

  const handleToggle = async (id: number) => {
    await apiRequest(`/api/resources/saved/${id}/toggle`, { method: 'PUT' });
    fetchSaved();
  };

  const handleDelete = async (id: number) => {
    await apiRequest(`/api/resources/saved/${id}`, { method: 'DELETE' });
    fetchSaved();
  };

  return (
    <DashboardLayout title="Learning Resources">
      <div className="space-y-6">
        <Card className="p-4 flex flex-col sm:flex-row gap-3">
          <div className="relative flex-1">
            <Search className="w-4 h-4 text-slate-400 absolute left-3.5 top-3" />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && fetchResources()}
              placeholder="Search topic (e.g. React, Machine Learning, Docker)..."
              className="w-full pl-10 pr-4 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-sm"
            />
          </div>
          <button
            onClick={() => fetchResources()}
            className="px-5 py-2 rounded-xl bg-blue-600 hover:bg-blue-700 text-white text-sm font-semibold"
          >
            Find Resources
          </button>
        </Card>

        {loading ? (
          <div className="grid md:grid-cols-2 gap-6">
            <SkeletonBlock className="h-64" />
            <SkeletonBlock className="h-64" />
          </div>
        ) : (
          <div className="grid lg:grid-cols-12 gap-6">
            {/* GitHub Open-Source Repositories */}
            <div className="lg:col-span-7 space-y-4">
              <div className="flex items-center justify-between">
                <h2 className="font-heading font-semibold text-lg flex items-center gap-2">
                  <Github className="w-5 h-5" /> Open-Source Projects & Roadmaps
                </h2>
                <Badge variant="slate">GitHub REST API</Badge>
              </div>
              <div className="grid sm:grid-cols-2 gap-4">
                {(data?.github?.items || []).map((repo: any) => (
                  <Card key={repo.url} className="p-4 flex flex-col justify-between">
                    <div>
                      <div className="flex items-center justify-between gap-2">
                        <Badge variant="blue">{repo.language}</Badge>
                        <span className="text-xs text-slate-500">★ {repo.stars?.toLocaleString()}</span>
                      </div>
                      <h3 className="font-semibold text-sm mt-2 truncate">{repo.title}</h3>
                      <p className="text-xs text-slate-500 mt-1 line-clamp-2">{repo.description}</p>
                    </div>
                    <div className="flex items-center justify-between pt-3 mt-3 border-t border-slate-100 dark:border-slate-800">
                      <a href={repo.url} target="_blank" rel="noreferrer" className="text-xs font-semibold text-blue-600 hover:underline inline-flex items-center gap-1">
                        View Repo <ExternalLink className="w-3 h-3" />
                      </a>
                      <button
                        onClick={() => handleSave(repo, 'github')}
                        className="text-xs text-slate-500 hover:text-teal-600 inline-flex items-center gap-1"
                      >
                        <Bookmark className="w-3.5 h-3.5" /> Save
                      </button>
                    </div>
                  </Card>
                ))}
              </div>

              {/* YouTube Educational Videos */}
              <div className="pt-4 space-y-3">
                <div className="flex items-center justify-between">
                  <h2 className="font-heading font-semibold text-lg flex items-center gap-2">
                    <Youtube className="w-5 h-5 text-rose-600" /> Video Tutorials
                  </h2>
                </div>
                {!data?.youtube?.items?.length ? (
                  <ConfigNotice
                    title="Video Tutorials Unavailable"
                    message={data?.youtube?.error || 'YouTube tutorials could not be loaded right now. Please try again later.'}
                  />
                ) : (
                  <div className="grid sm:grid-cols-2 gap-4">
                    {(data.youtube.items || []).map((vid: any) => (
                      <Card key={vid.url} className="p-4 space-y-2">
                        <h3 className="font-semibold text-sm line-clamp-2">{vid.title}</h3>
                        <p className="text-xs text-slate-500">{vid.channel}</p>
                        <div className="flex items-center justify-between pt-2">
                          <a href={vid.url} target="_blank" rel="noreferrer" className="text-xs font-semibold text-blue-600 hover:underline inline-flex items-center gap-1">
                            Watch <ExternalLink className="w-3 h-3" />
                          </a>
                          <button
                            onClick={() => handleSave(vid, 'youtube')}
                            className="text-xs text-slate-500 hover:text-teal-600 inline-flex items-center gap-1"
                          >
                            <Bookmark className="w-3.5 h-3.5" /> Save
                          </button>
                        </div>
                      </Card>
                    ))}
                  </div>
                )}
              </div>
            </div>

            {/* Saved Bookmarks */}
            <Card className="lg:col-span-5 p-5 h-fit space-y-4">
              <h3 className="font-heading font-semibold text-base">Saved Learning Bookmarks ({saved.length})</h3>
              {saved.length === 0 ? (
                <p className="text-xs text-slate-500">Bookmark repositories or tutorials to track your study list.</p>
              ) : (
                <div className="space-y-2.5">
                  {saved.map((item) => (
                    <div key={item.id} className="p-3 rounded-xl border border-slate-200 dark:border-slate-800 flex items-start justify-between gap-2">
                      <div className="min-w-0">
                        <a
                          href={item.url}
                          target="_blank"
                          rel="noreferrer"
                          className={`text-sm font-medium hover:underline block truncate ${item.completed ? 'line-through text-slate-400' : ''}`}
                        >
                          {item.title}
                        </a>
                        <p className="text-[11px] text-slate-500">{item.source} • {item.category}</p>
                      </div>
                      <div className="flex items-center gap-1.5 shrink-0">
                        <button onClick={() => handleToggle(item.id)} className="text-teal-600" title="Toggle completed">
                          <BookmarkCheck className="w-4 h-4" />
                        </button>
                        <button onClick={() => handleDelete(item.id)} className="text-slate-400 hover:text-rose-500" title="Remove">
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </Card>
          </div>
        )}
      </div>
    </DashboardLayout>
  );
};
