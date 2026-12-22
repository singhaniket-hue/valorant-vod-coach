-- Explicit Data API privileges for projects without default table grants.
-- Keep the row policies in 001 in force. Only the worker updates queue state.
grant select on public.profiles, public.submissions, public.worker_heartbeats to authenticated, service_role;
grant insert (user_id, source_type, source_url, r2_raw_upload_key, player_rank, agent_hint, map_hint, clip_window, notes, status) on public.submissions to authenticated;
grant update on public.submissions to service_role;
grant insert, update on public.worker_heartbeats to service_role;
