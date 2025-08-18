'use client';

import { useRouter } from 'next/navigation';

export default function AuthPage() {
  const router = useRouter();

  const handleGoogleSignIn = () => {
    // Redirect to backend start-google which issues Google's OAuth redirect
    window.location.href = (process.env.NEXT_PUBLIC_AUTH_ENDPOINT || 'http://localhost:8000') + '/v1/auth/start-google';
  };

  return (
    <div className="flex items-center justify-center min-h-screen">
      <div className="text-center">
        <h1 className="text-2xl font-semibold mb-4">Sign in to TraceRoot</h1>
        <button onClick={handleGoogleSignIn} className="px-4 py-2 bg-blue-600 text-white rounded">
          Sign in with Google
        </button>
      </div>
    </div>
  );
}
