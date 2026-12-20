-- ============================================================================
-- Valorant AI VOD Coach (`valorantvod.duvera.app`)
-- Migration 001: Profiles, Submissions Queue, Worker Heartbeats, RLS & Claim RPC
-- ============================================================================

create extension if not exists pgcrypto;

-- 1. PROFILES TABLE (synced from auth.users)
create table if not exists public.profiles (
  id uuid primary key references auth.users(id) on delete cascade,
  email text,
  display_name text,
  avatar_url text,
  riot_id text,
  default_rank text not null default 'Gold',
  role text not null default 'user' check (role in ('user', 'admin')),
  weekly_quota int not null default 2 check (weekly_quota >= 0),
  created_at timestamptz not null default now()
);

-- Admin check helper (SECURITY DEFINER avoids recursive RLS evaluation on profiles)
create or replace function public.is_admin()
returns boolean
language sql
stable
security definer
set search_path = public
as $$
  select exists (
    select 1
    from public.profiles
    where id = auth.uid()
      and role = 'admin'
  );
$$;

-- Trigger to auto-create public.profiles row on new Supabase Auth user
create or replace function public.handle_new_user()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
begin
  insert into public.profiles (id, email, display_name, avatar_url)
  values (
    new.id,
    new.email,
    coalesce(
      new.raw_user_meta_data ->> 'full_name',
      new.raw_user_meta_data ->> 'name',
      new.raw_user_meta_data ->> 'custom_claims.global_name',
      split_part(coalesce(new.email, 'player'), '@', 1)
    ),
    new.raw_user_meta_data ->> 'avatar_url'
  )
  on conflict (id) do update
    set email = excluded.email,
        avatar_url = coalesce(excluded.avatar_url, public.profiles.avatar_url);
  return new;
end;
$$;

drop trigger if exists on_auth_user_created on auth.users;
create trigger on_auth_user_created
  after insert on auth.users
  for each row execute function public.handle_new_user();

-- Prevent non-admin / non-service-role users from escalating their own role or quota
create or replace function public.guard_profile_privileged_columns()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
begin
  if current_setting('request.jwt.claim.role', true) is distinct from 'service_role'
     and not public.is_admin() then
    new.role := old.role;
    new.weekly_quota := old.weekly_quota;
  end if;
  return new;
end;
$$;

drop trigger if exists trg_guard_profile_cols on public.profiles;
create trigger trg_guard_profile_cols
  before update on public.profiles
  for each row execute function public.guard_profile_privileged_columns();


-- 2. SUBMISSIONS QUEUE TABLE
create table if not exists public.submissions (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  source_type text not null check (source_type in ('youtube', 'gdrive', 'r2_upload')),
  source_url text not null,
  r2_raw_upload_key text,
  player_rank text not null default 'Gold',
  agent_hint text,
  map_hint text,
  clip_window text,
  notes text,
  status text not null default 'queued' check (
    status in ('queued', 'downloading', 'extracting', 'analyzing', 'uploading', 'completed', 'failed')
  ),
  worker_id text,
  attempt_count int not null default 0,
  error_message text,
  report_json jsonb,
  r2_asset_prefix text,
  html_export_r2_key text,
  created_at timestamptz not null default now(),
  started_at timestamptz,
  completed_at timestamptz
);

create index if not exists idx_submissions_status_created
  on public.submissions (status, created_at asc);

create index if not exists idx_submissions_user_created
  on public.submissions (user_id, created_at desc);


-- 3. WORKER HEARTBEATS TABLE (for /admin live worker monitoring)
create table if not exists public.worker_heartbeats (
  worker_id text primary key,
  hostname text,
  agent_backend text,
  status text not null default 'idle',
  jobs_processed int not null default 0,
  last_message text,
  last_seen_at timestamptz not null default now()
);


-- 4. ROW LEVEL SECURITY (RLS)
alter table public.profiles enable row level security;
alter table public.submissions enable row level security;
alter table public.worker_heartbeats enable row level security;

-- Profiles Policies
drop policy if exists "Users can view own profile" on public.profiles;
create policy "Users can view own profile"
  on public.profiles for select
  using (auth.uid() = id or public.is_admin());

drop policy if exists "Users can update own profile" on public.profiles;
create policy "Users can update own profile"
  on public.profiles for update
  using (auth.uid() = id or public.is_admin())
  with check (auth.uid() = id or public.is_admin());

-- Submissions Policies (Users can SELECT and INSERT own rows; NO direct user UPDATE/DELETE)
drop policy if exists "Users can view own submissions and admins view all" on public.submissions;
create policy "Users can view own submissions and admins view all"
  on public.submissions for select
  using (auth.uid() = user_id or public.is_admin());

drop policy if exists "Users can insert own queued submissions" on public.submissions;
create policy "Users can insert own queued submissions"
  on public.submissions for insert
  with check (
    auth.uid() = user_id
    and status = 'queued'
    and attempt_count = 0
    and report_json is null
  );

drop policy if exists "Admins can update submissions" on public.submissions;
create policy "Admins can update submissions"
  on public.submissions for update
  using (public.is_admin())
  with check (public.is_admin());

-- Worker Heartbeats Policies (Admin read-only; service_role writes)
drop policy if exists "Admins can view worker heartbeats" on public.worker_heartbeats;
create policy "Admins can view worker heartbeats"
  on public.worker_heartbeats for select
  using (public.is_admin());


-- 5. ATOMIC JOB CLAIM RPC (`claim_next_submission`)
-- Uses FOR UPDATE SKIP LOCKED so multiple workers or overlapping polls never double-claim.
create or replace function public.claim_next_submission(p_worker_id text)
returns setof public.submissions
language plpgsql
security definer
set search_path = public
as $$
declare
  v_claimed public.submissions%rowtype;
begin
  select *
  into v_claimed
  from public.submissions
  where status = 'queued'
     or (
       status = 'failed'
       and attempt_count < 2
       and coalesce(error_message, '') not ilike 'AUTH_EXPIRED:%'
     )
  order by
    case when status = 'queued' then 0 else 1 end asc,
    created_at asc
  limit 1
  for update skip locked;

  if not found then
    return;
  end if;

  update public.submissions
  set status = 'downloading',
      worker_id = p_worker_id,
      started_at = now(),
      attempt_count = attempt_count + 1,
      error_message = null
  where id = v_claimed.id
  returning * into v_claimed;

  return next v_claimed;
end;
$$;

-- Lock down claim_next_submission strictly to service_role (local worker)
revoke execute on function public.claim_next_submission(text) from public, anon, authenticated;
grant execute on function public.claim_next_submission(text) to service_role;


-- 6. SAFE QUEUE POSITION HELPER RPC FOR USER DASHBOARD
create or replace function public.get_queue_position(p_submission_id uuid)
returns int
language plpgsql
stable
security definer
set search_path = public
as $$
declare
  v_target_created timestamptz;
  v_target_user uuid;
  v_target_status text;
  v_pos int;
begin
  select created_at, user_id, status
  into v_target_created, v_target_user, v_target_status
  from public.submissions
  where id = p_submission_id;

  if not found or (v_target_user <> auth.uid() and not public.is_admin()) then
    return null;
  end if;

  if v_target_status <> 'queued' then
    return 0;
  end if;

  select count(*)::int + 1
  into v_pos
  from public.submissions
  where status = 'queued'
    and created_at < v_target_created;

  return v_pos;
end;
$$;

grant execute on function public.get_queue_position(uuid) to authenticated, service_role;
