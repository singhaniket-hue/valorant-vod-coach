import Link from "next/link";

export const metadata = { title: "Privacy policy" };

export default function Privacy() {
  return (
    <main className="mx-auto max-w-3xl space-y-7 px-6 py-14 text-base leading-7 text-slate-300 [&_h2]:mb-2 [&_h2]:text-xl [&_h2]:font-semibold [&_h2]:text-white">
      <Link href="/" className="text-tactical-cyan">← Valorant VOD Coach</Link>
      <h1 className="text-4xl font-bold text-white">Privacy policy</h1>
      <section>
        <h2>Signing in</h2>
        <p>Supabase handles sign-in and uses cookies to keep you signed in. When you
        sign in with Google or Discord, we use your account ID, email, display name
        and profile image, when available, to identify your account and connect it
        to your reviews. We use your email to send report notifications through Resend.</p>
      </section>
      <section>
        <h2>What happens to your gameplay</h2>
        <p>Vercel hosts this website. Supabase stores submission details, including
        links, rank, notes and review status. Cloudflare R2 stores direct uploads
        and report media. A worker downloads your footage and sends gameplay screenshots and
        match details to Google&apos;s Gemini API for coaching analysis. Clips can include voice chat,
        player names and overlays. Only submit footage you have permission to share.</p>
      </section>
      <section>
        <h2>Access and retention</h2>
        <p>You and service administrators can access your reports. Anyone with a
        signed media link can open it until it expires. The worker attempts to delete
        the original direct upload after a successful review. Failed uploads may remain.
        Account data, submissions, reports, clips and annotated frames have no scheduled
        deletion date. Signing out does not delete them.</p>
      </section>
      <section>
        <h2>Questions and deletion requests</h2>
        <p>Contact the support address shown on the Google sign-in screen.
        Include your report ID if relevant. Keep passwords and private links out of your message.</p>
      </section>
    </main>
  );
}
