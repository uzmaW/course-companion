'use client';
import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { api } from '@/lib/api';
import { useAuthStore } from '@/store/auth';
import Navbar from '@/components/layout/Navbar';

interface Course {
  id: string;
  title: string;
  description: string;
  difficulty: string;
  estimated_hours: number;
}

export default function Home() {
  const router = useRouter();
  const { token, learnerId } = useAuthStore();
  const [courses, setCourses] = useState<Course[]>([]);
  const [enrolled, setEnrolled] = useState<string[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!token) { router.push('/login'); return; }
    load();
  }, [token]);

  async function load() {
    try {
      const [courseList, enrollmentData] = await Promise.all([
        api.courses.list(token!),
        learnerId ? api.learners.enrolledCourses(learnerId, token!) : Promise.resolve({ courses: [] }),
      ]);
      setCourses(courseList);
      setEnrolled(enrollmentData.courses.map(c => c.id));
    } catch { /* ignore */ }
    setLoading(false);
  }

  async function enroll(courseId: string) {
    if (!learnerId || !token) return;
    await api.learners.enroll(learnerId, courseId, token);
    setEnrolled([...enrolled, courseId]);
  }

  const difficultyColor = (d: string) =>
    d === 'beginner' ? 'bg-green-100 text-green-700' :
    d === 'intermediate' ? 'bg-yellow-100 text-yellow-700' : 'bg-red-100 text-red-700';

  if (loading) return <div className="flex h-screen items-center justify-center"><div className="animate-spin h-8 w-8 border-4 border-primary-500 border-t-transparent rounded-full" /></div>;

  return (
    <div>
      <Navbar />
      <main className="mx-auto max-w-6xl px-4 py-8">
        <h1 className="text-display-sm font-bold mb-2">Welcome back{learnerId ? `, ${useAuthStore.getState().learnerName}` : ''}</h1>
        <p className="text-neutral-600 mb-8">Continue your learning journey</p>

        {courses.length === 0 ? (
          <div className="rounded-xl border-2 border-dashed border-neutral-300 p-12 text-center">
            <h3 className="text-lg font-semibold text-neutral-600">No courses available yet</h3>
            <p className="text-neutral-400 mt-2">Check back later for new content</p>
          </div>
        ) : (
          <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
            {courses.map(c => (
              <div key={c.id} className="rounded-xl border bg-white p-6 hover:shadow-lg transition-shadow">
                <div className="flex items-start justify-between mb-3">
                  <span className={`rounded-full px-3 py-1 text-xs font-medium ${difficultyColor(c.difficulty)}`}>
                    {c.difficulty}
                  </span>
                  <span className="text-sm text-neutral-400">{c.estimated_hours}h</span>
                </div>
                <h3 className="text-lg font-semibold mb-2">{c.title}</h3>
                <p className="text-sm text-neutral-600 mb-4 line-clamp-2">{c.description}</p>
                {enrolled.includes(c.id) ? (
                  <button
                    onClick={() => router.push(`/courses/${c.id}/learn/ch-1`)}
                    className="w-full rounded-lg bg-primary-600 px-4 py-2 text-sm font-medium text-white hover:bg-primary-700 transition-colors"
                  >
                    Continue Learning
                  </button>
                ) : (
                  <button
                    onClick={() => enroll(c.id)}
                    className="w-full rounded-lg border border-primary-600 px-4 py-2 text-sm font-medium text-primary-600 hover:bg-primary-50 transition-colors"
                  >
                    Enroll Now
                  </button>
                )}
              </div>
            ))}
          </div>
        )}
      </main>
    </div>
  );
}
