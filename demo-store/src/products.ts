export type Product = {
  id: string;
  name: string;
  description: string;
  priceCents: number; // whole cents avoid rounding errors
  inStock: boolean;
};

export const products: Product[] = [
  { id: 'trail-mug', name: 'Trail Mug', description: 'Enamel mug, 350 ml.', priceCents: 1250, inStock: true },
  { id: 'camp-lantern', name: 'Camp Lantern', description: 'Rechargeable, 12 hours per charge.', priceCents: 3400, inStock: true },
  { id: 'wool-blanket', name: 'Wool Blanket', description: 'Recycled wool, 130 x 180 cm.', priceCents: 5900, inStock: true },
  { id: 'pocket-knife', name: 'Pocket Knife', description: 'Folding blade with a beech handle.', priceCents: 2800, inStock: true },
  { id: 'water-bottle', name: 'Water Bottle', description: 'Insulated steel, 750 ml.', priceCents: 2250, inStock: true },
  { id: 'trail-stove', name: 'Trail Stove', description: 'Folding stove for gas canisters.', priceCents: 4600, inStock: false },
];
