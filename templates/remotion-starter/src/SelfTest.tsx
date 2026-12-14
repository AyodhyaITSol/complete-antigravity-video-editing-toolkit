import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';

// Placeholder scene only. Every real video must get its OWN look (palette, fonts, layout, transitions).
export const SelfTest: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps, width} = useVideoConfig();
  const pop = spring({frame, fps, config: {damping: 12}});
  const sweep = interpolate(frame, [0, 90], [0, 360]);
  const s = width / 1080;
  return (
    <AbsoluteFill style={{background: 'conic-gradient(from ' + sweep + 'deg, #10131c, #1d2b53, #7e2553, #10131c)', alignItems: 'center', justifyContent: 'center'}}>
      <div style={{transform: 'scale(' + pop + ')', textAlign: 'center', color: '#fff4e0', fontFamily: '"Noto Sans Devanagari", "Noto Sans", sans-serif'}}>
        <div style={{fontSize: 120 * s, fontWeight: 800}}>नमस्ते</div>
        <div style={{fontSize: 54 * s, opacity: 0.85}}>Antigravity Video Kit</div>
        <div style={{fontSize: 40 * s, marginTop: 30 * s, letterSpacing: 4 * s}}>SELF-TEST {frame}</div>
      </div>
    </AbsoluteFill>
  );
};
