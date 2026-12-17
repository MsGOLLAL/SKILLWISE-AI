import React, { useEffect, useState } from 'react';
import { Bot, Send, Trash2, User as UserIcon } from 'lucide-react';
import { DashboardLayout } from '../components/DashboardLayout';
import { Card } from '../components/UI';
import { apiRequest } from '../lib/api';

const cleanMessageContent = (text: string) =>
  text
    .replace(/\[([^\]]+)\]\((https?:\/\/[^)]+)\)/g, '$1 ($2)')
    .replace(/^\s*\*\s+/gm, '- ')
    .replace(/\*\*/g, '')
    .replace(/\*/g, '');

const SUGGESTED_QUESTIONS = [
  'What skills do I need to become a data scientist?',
  'Which programming language should I learn first?',
  'How can I improve my career readiness score?',
  'What projects should I add to my resume?',
  'How should I prepare for internships?',
];

export const AssistantPage: React.FC = () => {
  const [messages, setMessages] = useState<Array<{ id?: number; role: string; content: string }>>([]);
  const [input, setInput] = useState('');
  const [sending, setSending] = useState(false);

  useEffect(() => {
    apiRequest<any[]>('/api/chat/history').then(setMessages).catch(() => {});
  }, []);

  const sendMessage = async (text: string) => {
    const trimmed = text.trim();
    if (!trimmed || sending) return;
    setMessages((prev) => [...prev, { role: 'user', content: trimmed }]);
    setInput('');
    setSending(true);
    try {
      const res = await apiRequest<any>('/api/chat', {
        method: 'POST',
        body: JSON.stringify({ message: trimmed }),
      });
      setMessages((prev) => [...prev, { id: res.id, role: 'assistant', content: res.content }]);
    } catch (err: any) {
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', content: `Error: ${err.message || 'Failed to reach AI Career Assistant.'}` },
      ]);
    } finally {
      setSending(false);
    }
  };

  const clearChat = async () => {
    await apiRequest('/api/chat/history', { method: 'DELETE' });
    setMessages([]);
  };

  return (
    <DashboardLayout title="AI Career Assistant">
      <div className="grid lg:grid-cols-12 gap-6 h-[calc(100vh-10rem)]">
        <Card className="lg:col-span-4 p-5 flex flex-col justify-between h-fit">
          <div className="space-y-4">
            <div>
              <h2 className="font-heading font-semibold text-base">Suggested Questions</h2>
              <p className="text-xs text-slate-500 mt-1">Ask anything about skills, projects, or interviews.</p>
            </div>
            <div className="space-y-2">
              {SUGGESTED_QUESTIONS.map((q) => (
                <button
                  key={q}
                  onClick={() => sendMessage(q)}
                  className="w-full text-left p-3 rounded-xl border border-slate-200 dark:border-slate-800 hover:border-blue-400 text-xs font-medium transition-colors"
                >
                  {q}
                </button>
              ))}
            </div>
          </div>
          <button
            onClick={clearChat}
            className="mt-6 w-full py-2 rounded-xl border border-rose-200 dark:border-rose-900 text-rose-600 text-xs font-semibold inline-flex items-center justify-center gap-1.5 hover:bg-rose-50 dark:hover:bg-rose-950/30"
          >
            <Trash2 className="w-3.5 h-3.5" /> Clear Conversation
          </button>
        </Card>

        <Card className="lg:col-span-8 flex flex-col overflow-hidden h-[560px] lg:h-full">
          <div className="flex-1 overflow-y-auto p-5 space-y-4">
            {messages.length === 0 && (
              <div className="h-full flex flex-col items-center justify-center text-center text-slate-500 space-y-2">
                <Bot className="w-10 h-10 text-blue-600" />
                <p className="font-medium text-sm text-slate-700 dark:text-slate-200">
                  Hi! I&apos;m your SkillWise AI Career Assistant.
                </p>
                <p className="text-xs max-w-sm">
                  Select a suggested question on the left or type your own career question below.
                </p>
              </div>
            )}
            {messages.map((m, i) => (
              <div key={i} className={`flex gap-3 ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                {m.role === 'assistant' && (
                  <div className="w-8 h-8 rounded-full bg-blue-600 text-white flex items-center justify-center shrink-0">
                    <Bot className="w-4 h-4" />
                  </div>
                )}
                <div
                  className={`max-w-[80%] p-3.5 rounded-2xl text-sm whitespace-pre-wrap ${
                    m.role === 'user'
                      ? 'bg-blue-600 text-white rounded-br-none'
                      : 'bg-slate-100 dark:bg-slate-800 text-slate-800 dark:text-slate-100 rounded-bl-none'
                  }`}
                >
                  {m.role === 'assistant' ? cleanMessageContent(m.content) : m.content}
                </div>
                {m.role === 'user' && (
                  <div className="w-8 h-8 rounded-full bg-teal-600 text-white flex items-center justify-center shrink-0">
                    <UserIcon className="w-4 h-4" />
                  </div>
                )}
              </div>
            ))}
            {sending && (
              <div className="flex items-center gap-2 text-xs text-slate-500">
                <Bot className="w-4 h-4 animate-bounce text-blue-600" /> Thinking...
              </div>
            )}
          </div>

          <form
            onSubmit={(e) => {
              e.preventDefault();
              sendMessage(input);
            }}
            className="p-4 border-t border-slate-200 dark:border-slate-800 flex gap-2"
          >
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Ask about career roadmaps, projects, or interview prep..."
              className="flex-1 px-4 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
            <button
              type="submit"
              disabled={sending || !input.trim()}
              className="px-4 py-2.5 rounded-xl bg-blue-600 hover:bg-blue-700 disabled:opacity-50 text-white font-semibold text-sm inline-flex items-center gap-1.5"
            >
              <Send className="w-4 h-4" /> Send
            </button>
          </form>
        </Card>
      </div>
    </DashboardLayout>
  );
};
