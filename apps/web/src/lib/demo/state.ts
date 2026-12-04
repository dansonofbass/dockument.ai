export const stages = [
  "Document preparation",
  "Text extraction",
  "Document segmentation",
  "Clause identification",
  "Evidence mapping",
  "Structured result generation",
] as const;
export type DemoState = Readonly<{
  step: number;
  running: boolean;
  started: boolean;
}>;
export const initialState: DemoState = {
  step: 0,
  running: false,
  started: false,
};
export type DemoAction = {
  type: "start" | "pause" | "replay" | "next" | "tick";
};
export function demoReducer(state: DemoState, action: DemoAction): DemoState {
  switch (action.type) {
    case "start":
      return {
        step: state.step === 6 ? 0 : state.step,
        started: true,
        running: true,
      };
    case "pause":
      return { ...state, running: false };
    case "replay":
      return { step: 0, running: true, started: true };
    case "tick":
      if (!state.running) return state;
    case "next": {
      const step = Math.min(6, state.step + 1);
      return {
        step,
        started: true,
        running: action.type === "tick" && step < 6,
      };
    }
  }
}
