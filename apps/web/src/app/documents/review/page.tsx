import { Suspense } from "react";
import ReviewWorkspace from "@/components/review";
export default function ReviewPage() {
  return (
    <Suspense fallback={<p className="wrap section">Loading workspace…</p>}>
      <ReviewWorkspace />
    </Suspense>
  );
}
