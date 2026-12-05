import { ImageResponse } from "next/og";
import { readFile } from "node:fs/promises";
import path from "node:path";
export const alt =
  "dockument.ai — Private contract intelligence. Built to run locally.";
export const size = { width: 1200, height: 630 };
export const contentType = "image/png";
export default async function SocialPreview() {
  const [font, logo] = await Promise.all([
    readFile(path.join(process.cwd(), "public/fonts/Ubuntu-Regular.ttf")),
    readFile(path.join(process.cwd(), "public/brand/logo-horizontal.png")),
  ]);
  return new ImageResponse(
    <div
      style={{
        display: "flex",
        flexDirection: "column",
        justifyContent: "space-between",
        width: "100%",
        height: "100%",
        background: "#171c23",
        color: "#f3f1ed",
        padding: 70,
        fontFamily: "Ubuntu",
        borderBottom: "8px solid #f05454",
      }}
    >
      <div
        style={{
          display: "flex",
          alignItems: "center",
          alignSelf: "flex-start",
          padding: 8,
          borderRadius: 8,
          background: "#f3f1ed",
        }}
      >
        <img
          src={`data:image/png;base64,${logo.toString("base64")}`}
          alt=""
          width={240}
          height={80}
        />
      </div>
      <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
        <div style={{ fontSize: 66, lineHeight: 1.12 }}>
          Contract intelligence.
        </div>
        <div style={{ fontSize: 66, lineHeight: 1.12, color: "#e7a28c" }}>
          Without compromising privacy.
        </div>
      </div>
      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          fontSize: 22,
          color: "#b6bdc7",
        }}
      >
        <span>Your contracts. Your infrastructure. Your control.</span>
        <span>dockument.ai</span>
      </div>
    </div>,
    {
      ...size,
      fonts: [{ name: "Ubuntu", data: font, weight: 400, style: "normal" }],
    },
  );
}
