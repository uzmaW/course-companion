'use client';
import { useRouter } from 'next/navigation';
import { useAuthStore } from '@/store/auth';

export default function Navbar() {
  const router = useRouter();
  const { token, learnerName, logout } = useAuthStore();

  return (
    <nav className="border-b bg-white">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3">
        <button onClick={() => router.push('/')} className="text-lg font-bold text-primary-700">
          Course Companion
        </button>
        <div className="flex items-center gap-4">
          {token && (
            <>
              <button onClick={() => router.push('/progress')} className="text-sm text-neutral-600 hover:text-neutral-900">
                Progress
              </button>
              <span className="text-sm text-neutral-500">{learnerName}</span>
              <button onClick={() => { logout(); router.push('/login'); }} className="rounded-lg border px-3 py-1.5 text-sm hover:bg-neutral-50">
                Logout
              </button>
            </>
          )}
        </div>
      </div>
    </nav>
  );
}
