import type { MetadataRoute } from "next";
import { docs } from "@/lib/documentation";
export default function sitemap(): MetadataRoute.Sitemap {
  return [
    "",
    "/demo",
    "/early-access",
    "/docs",
    "/privacy",
    "/terms",
    ...Object.keys(docs).map((slug) => "/docs/" + slug),
  ].map((route) => ({ url: "https://dockument.ai" + route }));
}
