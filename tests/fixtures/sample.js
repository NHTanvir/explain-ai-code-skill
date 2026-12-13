import { readFile } from "node:fs/promises";

export const DEFAULT_TIMEOUT = 5000;

export function parseConfig(text) {
  return JSON.parse(text);
}

export class Cache {
  constructor() {
    this.items = new Map();
  }
}

const retry = async (fn) => fn();
