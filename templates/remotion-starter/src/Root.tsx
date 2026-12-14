import React from 'react';
import {Composition} from 'remotion';
import {SelfTest} from './SelfTest';

// 9:16 reel. Self-test renders at half size to stay fast; real reels use 1080x1920.
export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="SelfTest" component={SelfTest} durationInFrames={90} fps={30} width={540} height={960} />
    <Composition id="Reel" component={SelfTest} durationInFrames={300} fps={30} width={1080} height={1920} />
  </>
);
