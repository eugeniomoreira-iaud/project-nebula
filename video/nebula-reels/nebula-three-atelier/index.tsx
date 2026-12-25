import React from 'react';
import { Composition, registerRoot, useCurrentFrame } from 'remotion';
import { Film, LENGTH } from './Film';
/** Chosen moments of the film, in seconds, one per frame: for checking. */
const Peek: React.FC<{ at: number[] }> = ({ at }) => <Film at={at[useCurrentFrame()]} />;
registerRoot(() => <>
  <Composition id="Film" component={Film} durationInFrames={LENGTH} fps={30} width={1080} height={1920} />
  <Composition id="Peek" component={Peek} defaultProps={{ at: [0] }} calculateMetadata={({ props }) => ({ durationInFrames: props.at.length })} fps={30} width={1080} height={1920} />
</>);
