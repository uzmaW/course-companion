# Course Companion Web Application

A modern, accessible web application built with Next.js for the Course Companion educational platform. This application provides learners with a rich interface for exploring courses, tracking progress, taking quizzes, and receiving AI-powered learning assistance.

## Features

The web application offers comprehensive course exploration with an intuitive course catalog featuring filtering by difficulty, search functionality, and detailed course pages with module breakdowns. The learning experience includes a clean reading interface with progress tracking, video content support, and interactive elements. Progress tracking features visual progress indicators, streak tracking, achievement badges, and leaderboard rankings. The quiz system provides interactive quizzes with multiple choice and true/false questions, immediate feedback with explanations, and detailed results with performance analytics. AI assistance integrates a ChatGPT-powered tutor for concept explanations and Socratic guidance, with contextual help that understands the learner's current course content. Gamification elements include XP points and leveling, achievement badges for milestones, daily streaks to encourage consistency, and leaderboards for healthy competition.

## Tech Stack

The frontend is built with Next.js 14 using the App Router for modern React patterns. TypeScript provides type safety throughout the codebase. Tailwind CSS handles styling with a custom design system. React Query manages server state and caching. NextAuth.js provides authentication with multiple providers. Playwright enables end-to-end testing.

## Getting Started

Clone the repository and navigate to the web application directory:

```bash
cd web
```

Install dependencies:

```bash
npm install
# or
yarn install
# or
pnpm install
```

Set up environment variables:

```bash
cp .env.example .env.local
```

Configure your environment variables in `.env.local`:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXTAUTH_URL=http://localhost:3000
NEXTAUTH_SECRET=your-secret-key
# Optional: Add OAuth provider keys
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret
```

Run the development server:

```bash
npm run dev
# or
yarn dev
# or
pnpm dev
```

Open [http://localhost:3000](http://localhost:3000) in your browser to view the application.

## Project Structure

```
web/
├── src/
│   ├── app/                    # Next.js App Router pages
│   │   ├── (auth)/            # Authentication routes
│   │   │   ├── login/
│   │   │   └── register/
│   │   ├── (dashboard)/       # Protected dashboard routes
│   │   │   ├── courses/
│   │   │   ├── progress/
│   │   │   ├── achievements/
│   │   │   └── leaderboard/
│   │   ├── course/[id]/       # Course detail pages
│   │   │   ├── learn/[moduleId]/[topicId]/
│   │   │   └── quiz/[quizId]/
│   │   ├── api/               # API routes
│   │   ├── layout.tsx
│   │   ├── page.tsx          # Landing page
│   │   └── globals.css
│   ├── components/            # React components
│   │   ├── ui/               # Base UI components
│   │   ├── course/           # Course-related components
│   │   ├── progress/         # Progress components
│   │   ├── quiz/             # Quiz components
│   │   ├── ai-tutor/         # AI tutor components
│   │   └── layout/           # Layout components
│   ├── lib/                   # Utility functions
│   │   ├── api.ts            # API client
│   │   ├── auth.ts           # Authentication utilities
│   │   ├── utils.ts          # Helper functions
│   │   └── constants.ts      # App constants
│   ├── hooks/                 # Custom React hooks
│   │   ├── useAuth.ts
│   │   ├── useProgress.ts
│   │   └── useQuiz.ts
│   ├── store/                 # State management
│   │   └── index.ts          # Zustand store
│   ├── types/                 # TypeScript type definitions
│   │   └── index.ts
│   └── styles/               # Global styles
├── public/                    # Static assets
│   ├── images/
│   └── fonts/
├── tests/                     # Playwright E2E tests
│   ├── e2e/
│   │   ├── courses.spec.ts
│   │   ├── quiz.spec.ts
│   │   └── progress.spec.ts
│   └── setup/
├── tailwind.config.ts
├── tsconfig.json
├── next.config.js
├── playwright.config.ts
└── package.json
```

## Key Components

### CourseCard

Displays course information in the catalog with thumbnail, title, difficulty badge, and progress indicator.

```tsx
import { CourseCard } from '@/components/course/CourseCard';

<CourseCard
  course={course}
  showProgress={true}
  onSelect={() => handleSelect(course.id)}
/>
```

### ProgressRing

Visual progress indicator showing course completion percentage.

```tsx
import { ProgressRing } from '@/components/progress/ProgressRing';

<ProgressRing
  progress={75}
  size={120}
  strokeWidth={10}
/>
```

### QuizQuestion

Interactive quiz question component with multiple choice and feedback display.

```tsx
import { QuizQuestion } from '@/components/quiz/QuizQuestion';

<QuizQuestion
  question={question}
  selectedAnswer={selectedAnswer}
  onAnswer={handleAnswer}
  showFeedback={showFeedback}
/>
```

### AITutor

AI-powered tutor chat component for getting help and explanations.

```tsx
import { AITutor } from '@/components/ai-tutor/AITutor';

<AITutor
  courseId={courseId}
  currentTopic={currentTopic}
  onExplanation={handleExplanation}
/>
```

## Authentication

The application uses NextAuth.js for authentication. Configure providers in `src/lib/auth.ts`:

```typescript
import NextAuth from "next-auth";
import GoogleProvider from "next-auth/providers/google";
import CredentialsProvider from "next-auth/providers/credentials";

export const authOptions = {
  providers: [
    GoogleProvider({
      clientId: process.env.GOOGLE_CLIENT_ID!,
      clientSecret: process.env.GOOGLE_CLIENT_SECRET!,
    }),
    CredentialsProvider({
      name: "Email",
      credentials: {
        email: { label: "Email", type: "email" },
        password: { label: "Password", type: "password" },
      },
      async authorize(credentials) {
        // Custom authentication logic
      },
    }),
  ],
};
```

## API Integration

The API client is configured in `src/lib/api.ts` with React Query providers:

```typescript
// Configure base query client
export const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 5 * 60 * 1000, // 5 minutes
      retry: 1,
    },
  },
});

// API functions
export async function getCourses(params: CourseFilters) {
  const response = await fetch('/api/courses?' + new URLSearchParams(params));
  return response.json();
}
```

## Testing

### Unit Tests

Run unit tests with Jest:

```bash
npm run test
npm run test:watch
npm run test:coverage
```

### End-to-End Tests

Run Playwright E2E tests:

```bash
# Install browsers
npx playwright install

# Run tests
npx playwright test

# Run with UI
npx playwright test --ui

# Run specific test
npx playwright test tests/e2e/courses.spec.ts
```

Example E2E test:

```typescript
import { test, expect } from '@playwright/test';

test('course catalog displays courses', async ({ page }) => {
  await page.goto('/courses');

  await expect(page.locator('[data-testid="course-card"]')).toHaveCountGreaterThan(0);
  await expect(page.locator('text=Getting Started')).toBeVisible();
});

test('quiz interaction flow', async ({ page }) => {
  await page.goto('/course/123/quiz/456');

  await page.locator('button:has-text("Option A")').click();
  await expect(page.locator('[data-testid="feedback"]')).toBeVisible();
  await page.locator('button:has-text("Next")').click();
});
```

## Development

### Code Style

The project uses ESLint and Prettier for code formatting:

```bash
# Run linting
npm run lint

# Format code
npm run format

# Check types
npm run type-check
```

### Component Generation

Generate new components with the CLI:

```bash
npm run generate:component MyComponent
npm run generate:page /courses
```

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| NEXT_PUBLIC_API_URL | Backend API URL | Yes |
| NEXTAUTH_URL | Application URL | Yes |
| NEXTAUTH_SECRET | Auth secret key | Yes |
| GOOGLE_CLIENT_ID | Google OAuth client ID | No |
| GOOGLE_CLIENT_SECRET | Google OAuth client secret | No |

## Deployment

### Vercel (Recommended)

Deploy to Vercel with zero configuration:

```bash
vercel
```

### Docker

Build and run with Docker:

```bash
docker build -t course-companion-web .
docker run -p 3000:3000 course-companion-web
```

### Kubernetes

Helm charts are available in the `deploy/helm/` directory:

```bash
helm upgrade --install course-companion-web ./deploy/helm \
  --set replicaCount=2 \
  --set env.NEXT_PUBLIC_API_URL=http://api:8000
```

## Performance

The application implements several performance optimizations. Static pages are pre-rendered using Static Site Generation for optimal loading speed. Images are optimized using next/image with automatic WebP conversion. API responses are cached with React Query to minimize redundant requests. Code splitting is automatic with Next.js dynamic imports for route-based splitting. Bundle analysis is available to identify large dependencies using `@next/bundle-analyzer`.

## Accessibility

The application follows WCAG 2.1 AA guidelines with semantic HTML structure, ARIA labels for interactive elements, keyboard navigation support throughout, and color contrast ratios meeting accessibility standards. Run accessibility audits with:

```bash
npm run test:a11y
```

## License

MIT License - See the root LICENSE file for details.
