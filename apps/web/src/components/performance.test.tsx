// @vitest-environment jsdom
import React from "react";
import { act, cleanup, render } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import { PerformanceComparison } from "./performance";
import { VerifiedPerformanceComparison } from "./verified-performance";
import {
  performanceConfiguration,
  verifiedPerformance,
} from "@/lib/performance";

const comparison = verifiedPerformance({
  ...performanceConfiguration,
  benchmark: {
    status: "verified",
    baselineScore: 60,
    currentScore: 66,
    evidence: {
      reportHref: "/docs/evaluation",
      verifiedOn: "2026-12-05",
      baselineRunId: "synthetic-baseline",
      modelRunId: "synthetic-model",
      scopeLabel: "Synthetic component test",
    },
  },
})!;
afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});
function media(reduced: boolean) {
  const value = {
    matches: reduced,
    addEventListener: vi.fn(),
    removeEventListener: vi.fn(),
  };
  vi.stubGlobal(
    "matchMedia",
    vi.fn(() => value),
  );
  return value;
}
it("publishes no scores or target while verification is pending", () => {
  const { container } = render(<PerformanceComparison />);
  expect(container.textContent).toContain("Verified comparison pending.");
  expect(container.textContent).not.toMatch(
    /89\.54|92\.67|14%|relative improvement/,
  );
  expect(container.querySelector(".benchmark-bars")).toBeNull();
  expect(container.querySelector("[data-benchmark-counter]")).toBeNull();
});
it("shows final measured values immediately with reduced motion", () => {
  media(true);
  const raf = vi.fn();
  vi.stubGlobal("requestAnimationFrame", raf);
  const { container } = render(
    <VerifiedPerformanceComparison comparison={comparison} />,
  );
  expect(
    container.querySelector(".benchmark-improvement strong")?.textContent,
  ).toBe("+10.00%");
  expect(container.textContent).toContain("+6.00 percentage points");
  expect(raf).not.toHaveBeenCalled();
});
it("animates visible counters/bars to the actual values and cancels on unmount", () => {
  media(false);
  let enter: () => void = () => {};
  const disconnect = vi.fn();
  vi.stubGlobal(
    "IntersectionObserver",
    class {
      constructor(callback: (entries: { isIntersecting: boolean }[]) => void) {
        enter = () => callback([{ isIntersecting: true }]);
      }
      observe() {}
      disconnect = disconnect;
    },
  );
  let next = 0;
  const frames = new Map<number, FrameRequestCallback>();
  const cancel = vi.fn((id: number) => frames.delete(id));
  vi.stubGlobal("requestAnimationFrame", (callback: FrameRequestCallback) => {
    frames.set(++next, callback);
    return next;
  });
  vi.stubGlobal("cancelAnimationFrame", cancel);
  const flush = (time: number) =>
    act(() => {
      const pending = [...frames.values()];
      frames.clear();
      pending.forEach((cb) => cb(time));
    });
  const { container, unmount } = render(
    <VerifiedPerformanceComparison comparison={comparison} />,
  );
  act(() => enter());
  flush(0);
  expect(
    container.querySelector(".benchmark-improvement strong")?.textContent,
  ).toBe("0.00%");
  flush(550);
  expect(
    container.querySelector(".benchmark-improvement strong")?.textContent,
  ).not.toBe("+10.00%");
  flush(1100);
  expect(
    container.querySelector(".benchmark-improvement strong")?.textContent,
  ).toBe("+10.00%");
  expect(
    (container.querySelectorAll(".benchmark-track span")[1] as HTMLElement)
      .style.width,
  ).toBe("66%");
  expect(
    container.querySelector(".benchmark-improvement .sr-only")?.textContent,
  ).toContain("+10.00% relative improvement");
  unmount();
  expect(cancel).toHaveBeenCalled();
  expect(disconnect).toHaveBeenCalled();
});
it("does not describe a regression as improvement", () => {
  media(true);
  const { container } = render(
    <VerifiedPerformanceComparison
      comparison={{
        ...comparison,
        relativeImprovement: -10,
        absoluteImprovement: -6,
      }}
    />,
  );
  expect(
    container.querySelector(".benchmark-improvement strong")?.textContent,
  ).toBe("-10.00%");
  expect(
    container.querySelector(".benchmark-improvement p")?.textContent,
  ).toContain("change");
});
