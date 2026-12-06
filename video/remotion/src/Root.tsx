import React from 'react';
import {Composition, Sequence} from 'remotion';
import {FPS} from './theme';
import {
  C1Hook,
  C2Question,
  C3Send,
  C4Panic,
  C5Numbers,
  C6Pilot,
  C7Vision,
} from './scenes';
import {
  FeatureDashboardDecode,
  FeatureDispatchEscrow,
  FeatureHiddenGate,
  FeatureNumbers,
  FeaturePanicMode,
  FeatureStegoSend,
  FeatureTrackingCode,
} from './features';

const W = 1920;
const H = 1080;

export const RemotionRoot: React.FC = () => {
  return (
    <>
      {/* Phim dự thi quốc tế 150s — khớp video/KICHBAN_VIDEO_QUOC_TE_150S.md */}
      <Composition
        id="StegShieldIntl150s"
        component={StegShieldFull}
        durationInFrames={4500}
        fps={FPS}
        width={W}
        height={H}
      />
      {/* 7 clip tính năng — dùng riêng cho gian hàng / Q&A / slide */}
      <Composition id="FeatureHiddenGate" component={FeatureHiddenGate} durationInFrames={360} fps={FPS} width={W} height={H} />
      <Composition id="FeatureStegoSend" component={FeatureStegoSend} durationInFrames={450} fps={FPS} width={W} height={H} />
      <Composition id="FeaturePanicMode" component={FeaturePanicMode} durationInFrames={240} fps={FPS} width={W} height={H} />
      <Composition id="FeatureDispatchEscrow" component={FeatureDispatchEscrow} durationInFrames={360} fps={FPS} width={W} height={H} />
      <Composition id="FeatureDashboardDecode" component={FeatureDashboardDecode} durationInFrames={450} fps={FPS} width={W} height={H} />
      <Composition id="FeatureTrackingCode" component={FeatureTrackingCode} durationInFrames={300} fps={FPS} width={W} height={H} />
      <Composition id="FeatureNumbers" component={FeatureNumbers} durationInFrames={900} fps={FPS} width={W} height={H} />
    </>
  );
};

/** Ghép 7 scene theo timeline của kịch bản 150s */
const StegShieldFull: React.FC = () => {
  return (
    <>
      <Sequence from={0} durationInFrames={450}><C1Hook /></Sequence>
      <Sequence from={450} durationInFrames={300}><C2Question /></Sequence>
      <Sequence from={750} durationInFrames={1050}><C3Send /></Sequence>
      <Sequence from={1800} durationInFrames={750}><C4Panic /></Sequence>
      <Sequence from={2550} durationInFrames={900}><C5Numbers /></Sequence>
      <Sequence from={3450} durationInFrames={450}><C6Pilot /></Sequence>
      <Sequence from={3900} durationInFrames={600}><C7Vision /></Sequence>
    </>
  );
};
