import type { Metadata } from "next";
import { ReportViewer } from "@/components/ReportViewer";
import { getDemoCoachingBundle } from "@/lib/demo-fixture";

export const metadata: Metadata = {
  title: "Interactive Demo Report (Ascendant 2 Astra · Corrode)",
  description:
    "Explore a complete 9-round Valorant AI VOD Coach report with telestrator freeze-frames, 0.5x slow-mo clips, and matched coach drills.",
};

export default function DemoReportPage() {
  const { report, bundledCoachClips } = getDemoCoachingBundle();

  return (
    <ReportViewer
      report={report}
      bundledCoachClips={bundledCoachClips}
      isDemo={true}
    />
  );
}
