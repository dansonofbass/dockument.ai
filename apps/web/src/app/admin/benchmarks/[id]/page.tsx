import { requireAdmin } from "@/lib/admin-server";
import { AdminConsole } from "@/components/admin-console";
export const dynamic = "force-dynamic";
export default async function Page({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  await requireAdmin();
  return <AdminConsole section="benchmark" identifier={(await params).id} />;
}
