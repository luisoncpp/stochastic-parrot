import { Composition, Still } from "remotion";
import { BoardPicture, ChartPicture, PICTURES, SCRIBBLE, ScribblePicture } from "./board";
import { COPIES, PAGES } from "./chorus";
import { CHORUS2 } from "./chorus2";
import { StochasticComposition } from "./Composition";
import { LIGHTS } from "./light";
import { PRINTS } from "./print";
import { DURATION_IN_FRAMES, SONG } from "./song";
import { Subtitles } from "./subtitles";
import { TITLE_PICTURE, TitleBoard } from "./thumbnail";
import { SCREENS, SHEETS } from "./verse2";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="Stochastic"
        component={StochasticComposition}
        durationInFrames={DURATION_IN_FRAMES}
        fps={SONG.fps}
        width={SONG.width}
        height={SONG.height}
      />
      <Composition
        id="Subtitles"
        component={Subtitles}
        durationInFrames={DURATION_IN_FRAMES}
        fps={SONG.fps}
        width={SONG.width}
        height={SONG.height}
      />
      <Still id="Board" component={BoardPicture} width={PICTURES.board.width} height={PICTURES.board.height} />
      <Still id="ThumbnailBoard" component={TitleBoard} width={TITLE_PICTURE.width} height={TITLE_PICTURE.height} />
      <Composition
        id="Chart"
        component={ChartPicture}
        durationInFrames={PICTURES.chart.frames}
        fps={SONG.fps}
        width={PICTURES.chart.width}
        height={PICTURES.chart.height}
      />
      <Composition
        id="Scribble"
        component={ScribblePicture}
        durationInFrames={SCRIBBLE.frames}
        fps={SONG.fps}
        width={SCRIBBLE.width}
        height={SCRIBBLE.height}
      />
      {LIGHTS.map(({ frames, ...light }) => (
        <Composition key={light.id} {...light} durationInFrames={frames} fps={SONG.fps} />
      ))}
      {PRINTS.map((print) => (
        <Still key={print.id} {...print} />
      ))}
      {SCREENS.map(({ frames, ...screen }) => (
        <Composition key={screen.id} {...screen} durationInFrames={frames} fps={SONG.fps} />
      ))}
      {COPIES.map(({ frames, ...copy }) => (
        <Composition key={copy.id} {...copy} durationInFrames={frames} fps={SONG.fps} />
      ))}
      {PAGES.map((page) => (
        <Still key={page.id} {...page} />
      ))}
      {CHORUS2.map((picture) => (
        <Still key={picture.id} {...picture} />
      ))}
      {SHEETS.map((sheet) => (
        <Still key={sheet.id} {...sheet} />
      ))}
    </>
  );
};
