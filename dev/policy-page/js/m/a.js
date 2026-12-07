import { twice } from "./b.js";
export let counter = 0;
export function bump() { counter++; }
export default function (n) { return twice(n) + 1; }
