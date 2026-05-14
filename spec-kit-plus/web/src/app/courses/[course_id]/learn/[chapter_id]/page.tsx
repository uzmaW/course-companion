'use client';
import { useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import { api } from '@/lib/api';
import { useAuthStore } from '@/store/auth';
import Navbar from '@/components/layout/Navbar';

export default function ChapterPage() {
  const params = useParams();
  const router = useRouter();
  const { token } = useAuthStore();
  const [chapter, setChapter] = useState<{ id: string; title: string; content: string; next_chapter_id?: string; previous_chapter_id?: string } | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!token) { router.push('/login'); return; }
    if (params.chapter_id && params.module_id) load();
  }, [params.chapter_id, params.module_id, token]);

  async function load() {
    try {
      const m = await api.modules.get(params.module_id as string, token!);
      const topic = m.topics.find(t => t.id === params.chapter_id);
      if (topic) {
        const idx = m.topics.findIndex(t => t.id === params.chapter_id);
        setChapter({
          id: topic.id,
          title: topic.title,
          content: topic.content || '',
          next_chapter_id: idx < m.topics.length - 1 ? m.topics[idx + 1].id : undefined,
          previous_chapter_id: idx > 0 ? m.topics[idx - 1].id : undefined,
        });
      }
    } catch { /* ignore */ }
    setLoading(false);
  }

  if (loading) return <div className="flex h-screen items-center justify-center"><div className="animate-spin h-8 w-8 border-4 border-primary-500 border-t-transparent rounded-full" /></div>;

  return (
    <div>
      <Navbar />
      <main className="mx-auto max-w-4xl px-4 py-8">
        {chapter ? (
          <>
            <div className="flex items-center justify-between mb-6">
              <button onClick={() => router.back()} className="text-sm text-primary-600 hover:underline">&larr; Back</button>
{params.course_id && (
                 <button onClick={() => router.push(`/quiz/${chapter.id}?courseId=${params.course_id}`)} className="rounded-lg bg-primary-600 px-4 py-2 text-sm text-white hover:bg-primary-700">
                  Take Quiz
                </button>
              )}
            </div>
            <h1 className="text-display-sm font-bold mb-6">{chapter.title}</h1>
            <div className="prose prose-neutral max-w-none">
              {chapter.content.split('\n').map((line, i) => {
                if (line.startsWith('# ')) return <h1 key={i} className="text-2xl font-bold mt-6 mb-3">{line.slice(2)}</h1>;
                if (line.startsWith('## ')) return <h2 key={i} className="text-xl font-semibold mt-5 mb-2">{line.slice(3)}</h2>;
                if (line.startsWith('### ')) return <h3 key={i} className="text-lg font-medium mt-4 mb-2">{line.slice(4)}</h3>;
                if (line.startsWith('- ')) return <li key={i} className="ml-4 text-neutral-700">{line.slice(2)}</li>;
                if (line.trim() === '') return <br key={i} />;
                return <p key={i} className="text-neutral-700 leading-relaxed mb-2">{line}</p>;
              })}
            </div>
            <div className="flex items-center justify-between mt-8 pt-6 border-t">
              {chapter.previous_chapter_id ? (
                <button onClick={() => router.push(`/courses/${params.course_id}/learn/${chapter.previous_chapter_id}`)} className="text-primary-600 hover:underline">&larr; Previous</button>
              ) : <div />}
              {chapter.next_chapter_id ? (
                <button onClick={() => router.push(`/courses/${params.course_id}/learn/${chapter.next_chapter_id}`)} className="rounded-lg bg-primary-600 px-4 py-2 text-white hover:bg-primary-700">Next &rarr;</button>
              ) : <div />}
            </div>
          </>
        ) : (
          <div className="text-center py-12">
            <h2 className="text-xl font-semibold text-neutral-600">Chapter not found</h2>
            <button onClick={() => router.push('/')} className="mt-4 text-primary-600 hover:underline">Back to courses</button>
          </div>
        )}
      </main>
    </div>
  );
}
