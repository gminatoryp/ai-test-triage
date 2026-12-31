import { readFileSync } from 'node:fs';
import { type FaultName, isOn } from './faults.ts';

const publicFolder = new URL('../public/', import.meta.url);

// Browser-side faults are made by changing a file as it is served.
type PageFault = { fault: FaultName; file: string; find: string; replaceWith: string };

const pageFaults: PageFault[] = [
  {
    fault: 'checkout_script_crashes',
    file: 'checkout.js',
    find: "document.querySelector('#checkout-form')",
    replaceWith: "document.querySelector('#order-form')",
  },
  { fault: 'form_labels_missing', file: 'checkout.html', find: '<label for=', replaceWith: '<span data-for=' },
  { fault: 'form_labels_missing', file: 'checkout.html', find: '</label>', replaceWith: '</span>' },
  { fault: 'form_labels_missing', file: 'index.html', find: '<label for=', replaceWith: '<span data-for=' },
  { fault: 'form_labels_missing', file: 'index.html', find: '</label>', replaceWith: '</span>' },
  { fault: 'button_contrast_too_low', file: 'style.css', find: '--button-text: #ffffff', replaceWith: '--button-text: #6f9c86' },
];

export function readPublicFile(file: string): string {
  let content = readFileSync(new URL(file, publicFolder), 'utf8');
  for (const change of pageFaults) {
    if (change.file !== file || !isOn(change.fault)) continue;
    if (!content.includes(change.find)) throw new Error(`Page fault text not found in ${file}`);
    content = content.replaceAll(change.find, change.replaceWith);
  }
  return content;
}
