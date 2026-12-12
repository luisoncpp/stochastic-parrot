import { Newspaper } from "./Newspaper";
import { Cover, Form, ProofPage, Tea } from "./Sheets";
import { Ticked } from "./Ticked";

const EDITIONS = [0, 1, 2, 3].map((edition) => ({
  id: `Paper${edition}`,
  component: () => <Newspaper edition={edition} />,
  width: 1824,
  height: 1344,
}));

/** Printed things, as stills. Their proportions are those of the props in blender/film/Private/holding.py. */
export const PRINTS = [
  ...EDITIONS,
  { id: "Proof", component: ProofPage, width: 1200, height: 1560 },
  { id: "Cover", component: Cover, width: 800, height: 1120 },
  { id: "Form", component: Form, width: 840, height: 1080 },
  { id: "Ticked", component: Ticked, width: 500, height: 620 },
  { id: "Tea", component: Tea, width: 600, height: 600 },
];
