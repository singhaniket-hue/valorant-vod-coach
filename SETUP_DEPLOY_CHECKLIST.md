# Production Setup & Deployment Checklist — `https://valorantvod.duvera.app`

Use this step-by-step runbook to deploy the **Valorant AI VOD Coach** web platform on Vercel (`valorantvod.duvera.app`), connect Supabase + Cloudflare R2 + Resend, and activate the 6-hour local Gemini Neon worker on your always-on machine.

---

## 1. Supabase Setup (Auth, Queue Schema & RLS)

1. **Create a Supabase Project** at https://supabase.com/dashboard (note your **Project URL**, **`anon` public key**, and **`service_role` secret key** under **Project Settings -> API**).
2. **Run the Database Migration:**
   - Open **SQL Editor -> New query**.
   - Paste the entire contents of [`supabase/migrations/001_initial_schema.sql`](./supabase/migrations/001_initial_schema.sql) and click **Run**.
   - Verify that `public.profiles`, `public.submissions`, `public.worker_heartbeats`, and the `public.claim_next_submission(p_worker_id)` RPC were created.
3. **Configure Auth URLs:**
   - Go to **Authentication -> URL Configuration**:
     - **Site URL:** `https://valorantvod.duvera.app`
     - **Redirect URLs (add both):**
       - `https://valorantvod.duvera.app/auth/callback`
       - `http://localhost:3000/auth/callback`
4. **Enable OAuth Providers (`Authentication -> Providers`):**
   - **Discord:**
     - Create an application at https://discord.com/developers/applications -> **OAuth2**.
     - Add Redirect URI: `https://<YOUR_PROJECT_REF>.supabase.co/auth/v1/callback`
     - Copy **Client ID** and **Client Secret** into Supabase **Discord** provider and toggle **Enable Sign in with Discord**.
   - **Google:**
     - Create an OAuth 2.0 Web Client ID in Google Cloud Console (`APIs & Services -> Credentials`).
     - Authorized JavaScript origins: `https://valorantvod.duvera.app`
     - Authorized redirect URI: `https://<YOUR_PROJECT_REF>.supabase.co/auth/v1/callback`
     - Paste **Client ID** and **Client Secret** into Supabase **Google** provider and enable it.
   - **Email (Magic Link + Password):** Enabled by default under **Authentication -> Providers -> Email**.
5. **Promote Your Account to Admin (after your first login):**
   ```sql
   update public.profiles
   set role = 'admin', weekly_quota = 999
   where email = 'your-email@duvera.app';
   ```

---

## 2. Cloudflare R2 Setup ($0 Egress Media Vault)

1. **Create R2 Bucket:**
   - In Cloudflare Dashboard -> **R2 Object Storage -> Create bucket**:
     - **Bucket name:** `valorant-vod-coach`
     - Keep public bucket access **disabled** (all private user clips, telestrator PNGs, and coach MP4s are served via 2-hour presigned GET URLs, unless you optionally configure a public CDN prefix for `coach-clips/`).
2. **Apply Bucket CORS Policy (Required for Direct Browser `<= 500 MB` MP4 Uploads & `<video>` Streaming):**
   - Open bucket `valorant-vod-coach` -> **Settings -> CORS Policy -> Edit CORS Policy** and paste:
   ```json
   [
     {
       "AllowedOrigins": [
         "https://valorantvod.duvera.app",
         "http://localhost:3000"
       ],
       "AllowedMethods": [
         "GET",
         "PUT",
         "HEAD"
       ],
       "AllowedHeaders": [
         "Content-Type",
         "Content-Length",
         "Range",
         "If-None-Match",
         "If-Modified-Since"
       ],
       "ExposeHeaders": [
         "ETag",
         "Content-Length",
         "Content-Range",
         "Accept-Ranges"
       ],
       "MaxAgeSeconds": 3600
     }
   ]
   ```
3. **Optional Lifecycle Rule for Stale Raw Uploads:**
   - Under **Settings -> Object lifecycle rules**, add a rule with prefix `raw-uploads/` to **Delete uploaded objects after 3 days** (safety net in case a user abandons a tab mid-upload; completed jobs already delete `raw-uploads/...` automatically).
4. **Create R2 S3 API Credentials:**
   - Go to **R2 Overview -> Manage R2 API Tokens -> Create API token**:
     - **Permissions:** `Object Read & Write` scoped to bucket `valorant-vod-coach`.
     - Save **Account ID**, **Access Key ID**, and **Secret Access Key**.
5. **Upload Verified Local Coach Clips Vault (`coach_clips/`) to R2:**
   - Populate `worker/.env` (from `worker/.env.example`) with your R2 keys, then run once from the repo root:
   ```bash
   # Windows PowerShell
   .\.venv\Scripts\python.exe worker\sync_coach_clips_r2.py

   # macOS / Linux
   ./.venv/bin/python worker/sync_coach_clips_r2.py
   ```
   - This idempotently syncs all 25 verified surgical H.264/AAC MP4 clips to `r2://valorant-vod-coach/coach-clips/<clip_id>.mp4`.

---

## 3. Resend Email Domain Verification

1. Open https://resend.com/domains -> **Add Domain**.
2. Add `valorantvod.duvera.app` (or root `duvera.app`) and publish the SPF/DKIM `TXT` / `MX` records in your `duvera.app` DNS zone.
3. Wait for status **Verified**, then create an API key (`Sending access`) at https://resend.com/api-keys.
4. Set `RESEND_FROM_EMAIL=coach@valorantvod.duvera.app` and `RESEND_API_KEY=re_...` in both Vercel and `worker/.env`.

---

## 4. Vercel Deployment & Custom Domain (`valorantvod.duvera.app`)

1. **Import GitHub Repository:**
   - Go to https://vercel.com/new and import `singhaniket-hue/valorant-vod-coach`.
   - **Framework Preset:** `Next.js`
   - **Root Directory:** **`web`** *(critical — click Edit next to Root Directory and select `web`)*.
2. **Set Environment Variables (Production + Preview):**
   Copy every key from [`web/.env.example`](./web/.env.example):
   ```ini
   NEXT_PUBLIC_APP_URL=https://valorantvod.duvera.app
   NEXT_PUBLIC_SUPABASE_URL=https://<YOUR_PROJECT_REF>.supabase.co
   NEXT_PUBLIC_SUPABASE_ANON_KEY=<YOUR_SUPABASE_ANON_KEY>
   SUPABASE_SERVICE_ROLE_KEY=<YOUR_SUPABASE_SERVICE_ROLE_KEY>
   R2_ACCOUNT_ID=<YOUR_CLOUDFLARE_ACCOUNT_ID>
   R2_ACCESS_KEY_ID=<YOUR_R2_ACCESS_KEY_ID>
   R2_SECRET_ACCESS_KEY=<YOUR_R2_SECRET_ACCESS_KEY>
   R2_BUCKET_NAME=valorant-vod-coach
   R2_PUBLIC_COACH_CLIPS_BASE_URL=
   RESEND_API_KEY=<YOUR_RESEND_API_KEY>
   RESEND_FROM_EMAIL=coach@valorantvod.duvera.app
   ADMIN_EMAILS=your-email@duvera.app
   ```
   *(Note: `RESEND_API_KEY` is primarily used by the local worker on completion, and keeping it in Vercel allows future web-triggered transactional notifications as well.)*
3. **Click Deploy** and verify `https://<project>.vercel.app/api/health` returns `"status": "ok"`.
4. **Attach Custom Domain `valorantvod.duvera.app`:**
   - In Vercel -> **Project Settings -> Domains**, add **`valorantvod.duvera.app`**.
   - In your DNS provider for `duvera.app` (e.g., Cloudflare DNS), add the `CNAME` record:
     - **Type:** `CNAME`
     - **Name:** `valorantvod`
     - **Target:** `cname.vercel-dns.com`
     - **Proxy status (if Cloudflare DNS):** **DNS only (grey cloud)** while Vercel provisions the SSL cert (or Full/Strict SSL).
   - Confirm `https://valorantvod.duvera.app`, `https://valorantvod.duvera.app/demo`, and `https://valorantvod.duvera.app/api/health` load over HTTPS.

---

## 5. Local 6-Hour Gemini Neon Worker Setup (`worker/`)

Your always-on local machine polls Supabase over outbound HTTPS every 6 hours — **zero router port-forwarding or inbound firewall rules required**.

1. **Create `worker/.env`:**
   ```bash
   cp worker/.env.example worker/.env
   ```
   Fill in `SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY`, `R2_*`, `RESEND_API_KEY`, and optional `DISCORD_ADMIN_WEBHOOK_URL`.
   Set `AGENT_BACKEND=gemini` and put `VOD_GEMINI_API_KEY` only in the worker's private environment. Enable paid access to `gemini-4-neon`. Set `VOD_GEMINI_ENABLED=1` when ready for queue processing. Set it to 0 to pause new claims. The worker uses Extra High reasoning and can continue a truncated response. Check logs for a final STOP and verify the saved report. The model access check alone does not verify billing.
2. **Run a Dry-Run Sanity Check (no network credentials required):**
   ```bash
   # Windows PowerShell
   .\.venv\Scripts\python.exe worker\poll_queue.py --dry-run --fixture "output\leoplayz_test\report.json"

   # macOS / Linux
   ./.venv/bin/python worker/poll_queue.py --dry-run --fixture "output/leoplayz_test/report.json"
   ```
3. **Run One Live Manual Poll (verifies Supabase heartbeat + idle exit or processes 1 queued test job):**
   ```bash
   # Windows PowerShell
   .\.venv\Scripts\python.exe worker\poll_queue.py --max-jobs 1

   # macOS / Linux
   ./.venv/bin/python worker/poll_queue.py --max-jobs 1
   ```
   Open `https://valorantvod.duvera.app/admin` and confirm your worker heartbeat (`local-neon-worker-01`) appears green!
4. **Install the 6-Hour Automatic Scheduler:**
   - **Windows (Task Scheduler — every 6 hours):**
     ```powershell
     .\worker\schedulers\install_windows_task.ps1
     # Trigger an immediate background run anytime:
     Start-ScheduledTask -TaskName "ValorantVodCoachWorker"
     ```
   - **macOS (`launchd` with `caffeinate -i` — every 21,600s / 6 hours):**
     ```bash
     chmod +x ./worker/schedulers/install_macos_scheduler.sh
     ./worker/schedulers/install_macos_scheduler.sh
     launchctl list | grep com.duvera.valorantvod.worker
     ```
   - **Linux (`cron` — `0 */6 * * *`):**
     ```bash
     chmod +x ./worker/schedulers/install_linux_cron.sh
     ./worker/schedulers/install_linux_cron.sh
     crontab -l | grep valorant-vod-coach-worker
     ```

---

## 6. End-to-End Go-Live Smoke Test

1. Visit `https://valorantvod.duvera.app/demo` in an incognito window — verify all 4 tabs, radar scorecard, round filter pills, player MP4 + `0.5x` toggle, telestrator freeze-frame lightbox, and inline coach clips play smoothly.
2. Sign in at `https://valorantvod.duvera.app/login` via Discord, Google, or Magic Link.
3. Submit a short 1-round YouTube clip (or `<= 500 MB` direct MP4 upload) at `https://valorantvod.duvera.app/dashboard`.
4. Trigger one manual worker run (`python worker/poll_queue.py --max-jobs 1`).
5. Confirm:
   - Dashboard badge progresses `Queued -> Downloading -> Extracting -> Analyzing -> Uploading -> Completed`.
   - Completion email arrives from `coach@valorantvod.duvera.app` with your direct `/reports/<id>` button.
   - `/reports/<id>` renders with private 2-hour presigned R2 media URLs and local `work/job_<id>/` + `output/job_<id>/` directories are cleaned up automatically.
