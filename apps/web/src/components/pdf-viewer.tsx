"use client";
import { useEffect, useRef, useState } from "react";
import type { PDFDocumentLoadingTask, RenderTask } from "pdfjs-dist";

/** Render untrusted PDF bytes as pixels; no PDF actions, scripts or external links execute. */
export default function PdfViewer({
  url,
  page,
  zoom,
  highlight,
}: {
  url: string;
  page: number;
  zoom: number;
  highlight?: { box: number[]; origin: string } | null;
}) {
  const canvas = useRef<HTMLCanvasElement>(null);
  const host = useRef<HTMLDivElement>(null);
  const [error, setError] = useState("");
  const [ready, setReady] = useState(false);
  const [width, setWidth] = useState(600);
  const [view, setView] = useState({ width: 0, scale: 1, naturalHeight: 0 });
  useEffect(() => {
    const element = host.current;
    if (!element) return;
    const observer = new ResizeObserver((entries) =>
      setWidth(entries[0].contentRect.width),
    );
    observer.observe(element);
    return () => observer.disconnect();
  }, []);
  useEffect(() => {
    let disposed = false;
    let loading: PDFDocumentLoadingTask | undefined;
    let render: RenderTask | undefined;
    async function draw() {
      try {
        const pdfjs = await import("pdfjs-dist");
        if (disposed) return;
        setReady(false);
        setError("");
        pdfjs.GlobalWorkerOptions.workerSrc = "/pdfjs/pdf.worker.min.mjs";
        loading = pdfjs.getDocument({
          url,
          enableXfa: false,
          standardFontDataUrl: "/pdfjs/standard_fonts/",
        });
        const document = await loading.promise;
        if (disposed) return;
        const source = await document.getPage(page);
        if (disposed || !canvas.current) return;
        const natural = source.getViewport({ scale: 1 });
        const scale =
          Math.max(0.1, (width - 24) / natural.width) * (zoom / 100);
        const viewport = source.getViewport({ scale });
        setView({
          width: viewport.width,
          scale,
          naturalHeight: natural.height,
        });
        const element = canvas.current;
        const ratio = Math.min(window.devicePixelRatio || 1, 2);
        element.width = Math.floor(viewport.width * ratio);
        element.height = Math.floor(viewport.height * ratio);
        element.style.width = `${viewport.width}px`;
        element.style.height = `${viewport.height}px`;
        render = source.render({
          canvas: element,
          viewport,
          transform: ratio === 1 ? undefined : [ratio, 0, 0, ratio, 0, 0],
        });
        await render.promise;
        if (!disposed) setReady(true);
      } catch (e) {
        if (!disposed) setError((e as Error).message);
      }
    }
    void draw();
    return () => {
      disposed = true;
      render?.cancel();
      void loading?.destroy();
    };
  }, [url, page, zoom, width]);
  return (
    <div className="pdf-canvas-host" ref={host}>
      {error ? (
        <p className="error" role="alert">
          PDF rendering failed: {error}
        </p>
      ) : (
        <>
          {!ready && <p className="caption">Rendering original PDF…</p>}
          <div
            style={{
              position: "relative",
              width: view.width || "auto",
              margin: "auto",
            }}
          >
            <canvas
              ref={canvas}
              aria-label={`Original PDF page ${page}`}
              data-rendered={ready ? "true" : "false"}
            />
            {ready && highlight && (
              <div
                aria-label="Verified source block highlight"
                style={{
                  position: "absolute",
                  pointerEvents: "none",
                  border: "2px solid #F05454",
                  background: "#F0545426",
                  left: highlight.box[0] * view.scale,
                  top:
                    (highlight.origin === "BOTTOMLEFT"
                      ? view.naturalHeight -
                        Math.max(highlight.box[1], highlight.box[3])
                      : Math.min(highlight.box[1], highlight.box[3])) *
                    view.scale,
                  width:
                    Math.abs(highlight.box[2] - highlight.box[0]) * view.scale,
                  height:
                    Math.abs(highlight.box[3] - highlight.box[1]) * view.scale,
                }}
              />
            )}
          </div>
        </>
      )}
      <a className="text-link" href={url} target="_blank" rel="noreferrer">
        Open original PDF
      </a>
    </div>
  );
}
