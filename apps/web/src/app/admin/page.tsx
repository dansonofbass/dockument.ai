import { requireAdmin } from "@/lib/admin-server";
import { AdminConsole } from "@/components/admin-console";
export const dynamic = "force-dynamic";
export default async function Admin() {
  await requireAdmin();
  return <AdminConsole section="overview" />;
}
