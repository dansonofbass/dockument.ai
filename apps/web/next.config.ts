import type { NextConfig } from "next";
import { loadEnvConfig } from "@next/env";
import path from "node:path";
if (!process.env.VERCEL) loadEnvConfig(path.resolve(process.cwd(), "../.."));
const config: NextConfig = {
  output: process.env.DOCKER_BUILD === "1" ? "standalone" : undefined,
  outputFileTracingRoot: path.resolve(process.cwd(), "../.."),
  images: { unoptimized: true },
  poweredByHeader: false,
};
export default config;
