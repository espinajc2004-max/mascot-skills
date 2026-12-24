export type Mood = "calm" | "cheer" | "happy" | "wow" | "wink" | "sleepy" | "sad" | "grumpy";
export type Act = "wave" | "jump" | "cheer" | "dance" | "nod" | "shake" | "wobble" | "tip" | "look" | (string & {});

export interface Key {
  /** ms after the start of the act */
  at: number;
  /** degrees, clockwise */
  turn?: number;
  /** in % of the mascot, to the right and down */
  x?: number;
  y?: number;
  /** wide and high */
  size?: [number, number];
  then?: "soft" | "up" | "down" | "snap" | (string & {});
}

export interface ActOf {
  ms: number;
  mood?: Mood;
  needs?: string;
  bones: Record<string, Key[]>;
}

export interface Self {
  has(bone: string): boolean;
  arm: string;
  arms(fn: (arm: string, side: 1 | -1) => Key[]): Record<string, Key[]>;
  each(...namesAndFn: [...string[], (name: string) => Key[]]): Record<string, Key[]>;
  aim(arm: string, degrees: number): number;
}

export class MascotPuppet extends HTMLElement {
  static acts: Record<string, (self: Self) => ActOf>;
  static act(name: string, make: (self: Self) => ActOf): void;
  mood: Mood;
  can(act: Act): boolean;
  play(act: Act, how?: { now?: boolean }): Promise<boolean>;
  lookAt(target: Element | null): void;
  lookAt(x: number, y: number): void;
  talk(ms?: number): void;
}
