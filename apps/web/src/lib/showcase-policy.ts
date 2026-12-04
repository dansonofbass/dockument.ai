/** The public showcase has no route to the analysis control plane. */
export function publicEndpoint(
  parts: readonly string[],
  method: string,
): boolean {
  return parts.join("/") === "v1/early-access" && method === "POST";
}
