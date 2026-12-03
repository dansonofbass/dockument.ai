import { notFound } from "next/navigation";
import { requireAdmin } from "@/lib/admin-server";
import { AdminConsole } from "@/components/admin-console";
export const dynamic = "force-dynamic";
export default async function Page({
  params,
}: {
  params: Promise<{ section: string }>;
}) {
  await requireAdmin();
  const { section } = await params;
  if (
    ![
      "providers",
      "models",
      "benchmarks",
      "documents",
      "settings",
      "logs",
    ].includes(section)
  )
    notFound();
  return <AdminConsole section={section} />;
}
