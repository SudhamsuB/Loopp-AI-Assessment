# Deployment checklist

1. Create a GitHub repository and push the source (exclude secrets). `git init`, `git add .`, `git commit -m "Initial ResolveAI prototype"`, then add your own remote and push.
2. Deploy backend using a Docker web service (for example Render). Set Dockerfile path `backend/Dockerfile` and build context repository root. Set PORT as required by host, DEMO_SECRET to a strong secret, ALLOWED_ORIGINS to your HTTPS frontend URL, and optionally OPENAI_API_KEY and model settings. Configure persistent disk and SQLITE_PATH on that disk; use one backend worker/instance for this SQLite prototype. If using PostgreSQL, enable pgvector and set DATABASE_URL to your connection string. Verify `/health`.
3. Deploy frontend as Next.js (for example Vercel), root directory `frontend`. Set NEXT_PUBLIC_API_URL to your HTTPS backend URL before build. Redeploy after changing it.
4. Restrict access to a private demo audience until real auth, rate limits and quotas are in place. Do not commit `.env` or API keys. For a no-key demo, deterministic local mode avoids OpenAI charges.
5. Test CORS, session restoration, microphone permission, SSE, approval, interruption and all failure cases from the deployed URL. If the backend proxy buffers SSE, disable buffering. Check logs and browser console. Use a persistent backend disk for SQLite.
6. Add the verified demo URL to README. Record Loom with webcam and screen; add the share link after testing. Neither URL exists in this archive.

## Environment limitations
No hosting account, GitHub publishing access, OpenAI credentials or Loom recording access were supplied. npm packages were not cached in the build environment. Deployment and browser testing are outstanding. Host pricing and platform configuration should be confirmed before provisioning.
