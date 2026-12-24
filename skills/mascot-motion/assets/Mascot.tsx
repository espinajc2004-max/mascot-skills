"use client";

import { useEffect, type CSSProperties, type DetailedHTMLProps, type HTMLAttributes, type Ref } from "react";
import type { MascotPuppet, Mood } from "./mascot-puppet";

type Tag = DetailedHTMLProps<HTMLAttributes<MascotPuppet>, MascotPuppet> & { src?: string; mood?: Mood; look?: string; idle?: string; enter?: string };

declare module "react" {
  // eslint-disable-next-line @typescript-eslint/no-namespace -- how React lets you add a tag
  namespace JSX {
    interface IntrinsicElements {
      "mascot-puppet": Tag;
    }
  }
}

interface Props {
  /** public/mascots/<name>.json, .webp and -still.webp */
  name: string;
  /** Of the still picture: it holds the place. */
  width: number;
  height: number;
  /** Who it is, or "" when it is only decoration. */
  alt: string;
  mood?: Mood;
  enter?: "pop" | "drop" | "peek";
  /** Acts it may do by itself, "wave,nod", or "off". */
  idle?: string;
  look?: "pointer" | "off";
  /** For the one that people see first. */
  priority?: boolean;
  className?: string;
  style?: CSSProperties;
  /** To play(), lookAt() and talk(). In React 18 call it something else, such as `puppet`. */
  ref?: Ref<MascotPuppet>;
}

/** A mascot that is alive. On the server and before the script it is its still picture. */
export function Mascot({ name, width, height, alt, mood, enter, idle, look, priority, className, style, ref }: Props) {
  useEffect(() => {
    void import("./mascot-puppet.js");
  }, []);

  return (
    <span className={className} style={{ display: "inline-block", ...style }}>
      <mascot-puppet ref={ref} src={`/mascots/${name}.json`} mood={mood} enter={enter} idle={idle} look={look} style={{ width: "100%" }}>
        {/* eslint-disable-next-line @next/next/no-img-element -- cut to size already */}
        <img src={`/mascots/${name}-still.webp`} width={width} height={height} alt={alt} loading={priority ? "eager" : "lazy"} fetchPriority={priority ? "high" : undefined} decoding="async" />
      </mascot-puppet>
    </span>
  );
}
