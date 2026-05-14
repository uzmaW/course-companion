'use client';
import { create } from 'zustand';

interface CourseProgress {
  courseId: string;
  title: string;
  completionPercentage: number;
  chaptersCompleted: number;
  totalChapters: number;
}

interface ProgressState {
  progress: CourseProgress[];
  streak: number;
  totalXp: number;
  totalTimeMinutes: number;
  setProgress: (p: CourseProgress[]) => void;
  setStreak: (s: number) => void;
  setTotalXp: (x: number) => void;
  setTotalTimeMinutes: (t: number) => void;
}

export const useProgressStore = create<ProgressState>((set) => ({
  progress: [],
  streak: 0,
  totalXp: 0,
  totalTimeMinutes: 0,
  setProgress: (p) => set({ progress: p }),
  setStreak: (s) => set({ streak: s }),
  setTotalXp: (x) => set({ totalXp: x }),
  setTotalTimeMinutes: (t) => set({ totalTimeMinutes: t }),
}));
