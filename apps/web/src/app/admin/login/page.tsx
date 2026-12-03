import { AdminLogin } from "@/components/admin-login";
export default function LoginPage() {
  return (
    <div className="wrap section prose">
      <p className="eyebrow">PRIVATE OWNER CONSOLE</p>
      <h1 className="page-title">Administrator sign in.</h1>
      <p>
        Use the owner credentials configured on this server. There is no
        administrator registration or public access to owner API keys.
      </p>
      <AdminLogin />
      <p className="caption">
        Production requires a strong password hash, authentication secret and
        durable PostgreSQL. A missing configuration disables access.
      </p>
    </div>
  );
}
