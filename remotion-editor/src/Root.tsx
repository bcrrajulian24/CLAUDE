import React from "react";
import { Composition } from "remotion";
import { Reel } from "./Reel";
import type { Plan } from "./types";

const emptyPlan: Plan = {
  fps: 30,
  width: 1080,
  height: 1920,
  video: "",
  segments: [{ src: 0, dur: 1 }],
  words: [],
  subtitles: { style: "none" },
  layout: { type: "full" },
  overlays: [],
};

// Render: npx remotion render Reel out/x.mp4 --props=../jobs/<job>/plan.json
export const RemotionRoot: React.FC = () => (
  <Composition
    id="Reel"
    component={Reel as unknown as React.FC<Record<string, unknown>>}
    defaultProps={{ plan: emptyPlan }}
    calculateMetadata={({ props }) => {
      const plan = (props as { plan: Plan }).plan;
      const total = plan.segments.reduce((a, s) => a + s.dur, 0);
      return {
        durationInFrames: Math.max(1, Math.round((total + (plan.tail ?? 0)) * plan.fps)),
        fps: plan.fps,
        width: plan.width,
        height: plan.height,
      };
    }}
  />
);
