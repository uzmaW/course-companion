'use client';
import { useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import { api } from '@/lib/api';
import { useAuthStore } from '@/store/auth';
import Navbar from '@/components/layout/Navbar';

interface Question {
  id: string;
  question: string;
  options?: Record<string, string>;
  points: number;
}

export default function QuizPage() {
  const params = useParams();
  const router = useRouter();
  const { token, learnerId } = useAuthStore();
  const [quiz, setQuiz] = useState<{ id: string; title: string; questions: Question[] } | null>(null);
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [current, setCurrent] = useState(0);
  const [submitted, setSubmitted] = useState(false);
  const [result, setResult] = useState<{ passed: boolean; score: number; results: { question_id: string; is_correct: boolean; correct_answer: string; explanation: string }[] } | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!token) { router.push('/login'); return; }
    if (params.chapter_id) load();
  }, [params.chapter_id, token]);

  async function load() {
    try {
      // Generate a quiz for this topic (chapter_id is the topic_id)
      const q = await api.quizzes.generate(params.course_id as string, params.chapter_id as string, 5, token!);
      setQuiz(q);
    } catch { /* ignore */ }
    setLoading(false);
  }

  async function handleSubmit() {
    if (!quiz || !learnerId) return;
    try {
      // Submit each answer
      let completedAll = true;
      const results: { question_id: string; is_correct: boolean; correct_answer: string; explanation: string }[] = [];
      for (const q of quiz.questions) {
        if (answers[q.id]) {
          try {
            const r = await api.quizzes.submitAnswer(quiz.id, q.id, answers[q.id], learnerId, token!);
            results.push({ question_id: q.id, is_correct: r.is_correct, correct_answer: r.correct_answer, explanation: r.explanation });
          } catch {
            completedAll = false;
          }
        } else {
          completedAll = false;
        }
      }
      // Get final results
      if (completedAll && learnerId) {
        const finalResult = await api.quizzes.results(quiz.id, learnerId, token!);
        setResult(finalResult);
      } else {
        setResult({
          passed: false,
          score: 0,
          results,
        });
      }
      setSubmitted(true);
    } catch { /* ignore */ }
  }

  if (loading) return <div className="flex h-screen items-center justify-center"><div className="animate-spin h-8 w-8 border-4 border-primary-500 border-t-transparent rounded-full" /></div>;
  if (!quiz) return <div className="flex h-screen items-center justify-center"><p className="text-neutral-500">Quiz not found</p></div>;

  if (submitted && result) {
    return (
      <div>
        <Navbar />
        <main className="mx-auto max-w-2xl px-4 py-8">
          <div className={`rounded-xl border p-6 text-center ${result.passed ? 'bg-green-50 border-green-200' : 'bg-red-50 border-red-200'}`}>
            <div className={`text-4xl font-bold mb-2 ${result.passed ? 'text-green-600' : 'text-red-600'}`}>{result.score}%</div>
            <p className="text-lg font-medium mb-1">{result.passed ? 'Passed!' : 'Not quite'}</p>
            <p className="text-sm text-neutral-500">{result.results.filter(r => r.is_correct).length} of {result.results.length} correct</p>
          </div>
          <div className="mt-6 space-y-4">
            {result.results.map((r, i) => (
              <div key={r.question_id} className={`rounded-lg border p-4 ${r.is_correct ? 'bg-green-50 border-green-200' : 'bg-red-50 border-red-200'}`}>
                <div className="flex items-start gap-2">
                  <span className={`mt-0.5 text-lg ${r.is_correct ? 'text-green-600' : 'text-red-600'}`}>{r.is_correct ? '✓' : '✗'}</span>
                  <div>
                    <p className="font-medium text-sm">{quiz.questions[i]?.question}</p>
                    <p className="text-xs text-neutral-500 mt-1">Correct: {r.correct_answer}</p>
                    <p className="text-xs text-neutral-600 mt-1">{r.explanation}</p>
                  </div>
                </div>
              </div>
            ))}
          </div>
          <button onClick={() => router.push('/')} className="mt-6 w-full rounded-lg bg-primary-600 px-4 py-2.5 text-white hover:bg-primary-700">Back to Courses</button>
        </main>
      </div>
    );
  }

  const q = quiz.questions[current];
  if (!q) return null;

  return (
    <div>
      <Navbar />
      <main className="mx-auto max-w-2xl px-4 py-8">
        <div className="flex items-center justify-between mb-6">
          <h1 className="text-xl font-bold">{quiz.title}</h1>
          <span className="text-sm text-neutral-500">{current + 1} / {quiz.questions.length}</span>
        </div>
        <div className="w-full bg-neutral-200 rounded-full h-2 mb-6">
          <div className="bg-primary-600 h-2 rounded-full transition-all" style={{ width: `${((current + 1) / quiz.questions.length) * 100}%` }} />
        </div>
        <div className="rounded-xl border bg-white p-6">
          <p className="text-sm text-neutral-500 mb-1">Question {current + 1}</p>
          <p className="text-lg font-medium mb-4">{q.question}</p>
          {q.options && (
            <div className="space-y-2">
              {Object.entries(q.options).map(([key, value]) => (
                <label key={key} className={`flex items-center gap-3 rounded-lg border p-3 cursor-pointer transition-colors ${answers[q.id] === key ? 'border-primary-500 bg-primary-50' : 'hover:bg-neutral-50'}`}>
                  <input type="radio" name={q.id} value={key} checked={answers[q.id] === key} onChange={() => setAnswers({ ...answers, [q.id]: key })} className="text-primary-600" />
                  <span className="text-sm"><span className="font-medium">{key}.</span> {value}</span>
                </label>
              ))}
            </div>
          )}
        </div>
        <div className="flex justify-between mt-6">
          <button disabled={current === 0} onClick={() => setCurrent(current - 1)} className="rounded-lg border px-4 py-2 text-sm disabled:opacity-30 hover:bg-neutral-50">Previous</button>
          {current < quiz.questions.length - 1 ? (
            <button onClick={() => setCurrent(current + 1)} className="rounded-lg bg-primary-600 px-4 py-2 text-sm text-white hover:bg-primary-700">Next</button>
          ) : (
            <button onClick={handleSubmit} disabled={Object.keys(answers).length < quiz.questions.length} className="rounded-lg bg-green-600 px-6 py-2 text-sm text-white hover:bg-green-700 disabled:opacity-50">Submit</button>
          )}
        </div>
      </main>
    </div>
  );
}