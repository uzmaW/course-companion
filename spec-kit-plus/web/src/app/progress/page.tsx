'use client';
import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { useAuthStore } from '@/store/auth';
import { api } from '@/lib/api';
import Navbar from '@/components/layout/Navbar';

export default function ProgressPage() {
  const router = useRouter();
  const { token, learnerId } = useAuthStore();
  const [data, setData] = useState<{
    courses: { course_id: string; course_title: string; completion_percentage: number }[];
    total_time_spent_seconds: number;
    total_lessons_completed: number;
    total_quizzes_completed: number;
    streak: number;
    stats: { lessons_completed: number; quizzes_completed: number; average_quiz_score: number; current_streak: number };
    achievements: { achievement_name: string; tier: string }[];
  } | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!token) { router.push('/login'); return; }
    if (learnerId) load();
  }, [token, learnerId]);

  async function load() {
    try {
      const [p, s, st, a] = await Promise.all([
        api.progress.get(learnerId!, token!),
        api.progress.streaks(learnerId!, token!),
        learnerId ? api.learners.stats(learnerId, token!) : Promise.resolve(null),
        learnerId ? api.achievements.list(learnerId, token!) : Promise.resolve([]),
      ]);
      setData({
        courses: p.courses,
        total_time_spent_seconds: p.total_time_spent_seconds,
        total_lessons_completed: p.total_lessons_completed,
        total_quizzes_completed: p.total_quizzes_completed,
        streak: s.current_streak,
        stats: st || { lessons_completed: 0, quizzes_completed: 0, average_quiz_score: 0, current_streak: 0 },
        achievements: a.map((x: { achievement_name: string; tier: string }) => ({ achievement_name: x.achievement_name, tier: x.tier })),
      });
    } catch { /* ignore */ }
    setLoading(false);
  }

  if (loading) return <div className="flex h-screen items-center justify-center"><div className="animate-spin h-8 w-8 border-4 border-primary-500 border-t-transparent rounded-full" /></div>;

  return (
    <div>
      <Navbar />
      <main className="mx-auto max-w-4xl px-4 py-8">
        <h1 className="text-display-sm font-bold mb-6">Your Progress</h1>

        <div className="grid gap-4 md:grid-cols-4 mb-8">
          <div className="rounded-xl border bg-white p-4 text-center">
            <div className="text-2xl font-bold text-primary-600">{data?.streak || 0}</div>
            <div className="text-xs text-neutral-500 mt-1">Day Streak</div>
          </div>
          <div className="rounded-xl border bg-white p-4 text-center">
            <div className="text-2xl font-bold text-green-600">{data?.total_lessons_completed || 0}</div>
            <div className="text-xs text-neutral-500 mt-1">Lessons Done</div>
          </div>
          <div className="rounded-xl border bg-white p-4 text-center">
            <div className="text-2xl font-bold text-secondary-600">{data?.total_quizzes_completed || 0}</div>
            <div className="text-xs text-neutral-500 mt-1">Quizzes Taken</div>
          </div>
          <div className="rounded-xl border bg-white p-4 text-center">
            <div className="text-2xl font-bold text-warning-600">{Math.round(data?.stats.average_quiz_score || 0)}%</div>
            <div className="text-xs text-neutral-500 mt-1">Avg Score</div>
          </div>
        </div>

        {data?.courses && data.courses.length > 0 ? (
          data.courses.map(c => (
            <div key={c.course_id} className="rounded-xl border bg-white p-5 mb-3">
              <div className="flex items-center justify-between mb-2">
                <h3 className="font-semibold">{c.course_title}</h3>
                <span className="text-sm text-neutral-500">{Math.round(c.completion_percentage)}%</span>
              </div>
              <div className="w-full bg-neutral-200 rounded-full h-2.5">
                <div className="bg-primary-600 h-2.5 rounded-full transition-all" style={{ width: `${c.completion_percentage}%` }} />
              </div>
            </div>
          ))
        ) : (
          <div className="rounded-xl border bg-white p-6 text-center text-neutral-500">
            No courses enrolled yet
          </div>
        )}

        {data?.achievements && data.achievements.length > 0 && (
          <div className="mt-8">
            <h2 className="text-lg font-semibold mb-3">Achievements</h2>
            <div className="flex flex-wrap gap-2">
              {data.achievements.map((a, i) => (
                <span key={i} className={`rounded-full px-3 py-1 text-xs font-semibold ${
                  a.tier === 'gold' ? 'bg-yellow-100 text-yellow-700' :
                  a.tier === 'silver' ? 'bg-gray-100 text-gray-600' :
                  'bg-orange-100 text-orange-700'
                }`}>{a.achievement_name}</span>
              ))}
            </div>
          </div>
        )}

        <div className="mt-8 rounded-xl border bg-white p-5">
          <h3 className="font-semibold mb-2">Learning Time</h3>
          <p className="text-neutral-600">
            {data ? Math.round(data.total_time_spent_seconds / 60) : 0} minutes total
          </p>
        </div>
      </main>
    </div>
  );
}