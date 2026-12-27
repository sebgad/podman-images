// The Porchboard logo: a photo board under a porch roof. The house is in
// currentColor, so it recolors per surface; one picture is always amber.
// rebrand/build-icons.py draws the same mark for the icon files.

import { cn } from "@/lib/cn";
import { tr } from "@/lib/i18n";

// The mark's color on the gradient and on dark surfaces.
const PAPER = "#F8FAFC";

function Mark({ size }: { size: number }) {
  return (
    <svg width={size} height={size} viewBox="8 8 80 80" fill="currentColor" aria-hidden="true">
      <path
        d="M14 43.5 42.7 17.6a8 8 0 0 1 10.6 0L82 43.5V74a8 8 0 0 1-8 8H22a8 8 0 0 1-8-8Z"
        fill="none"
        stroke="currentColor"
        strokeWidth="7"
        strokeLinejoin="round"
      />
      <rect x="27" y="43" width="19" height="27" rx="3" />
      <rect x="51" y="43" width="18" height="11" rx="3" fill="#FBBF24" />
      <rect x="51" y="59" width="18" height="11" rx="3" />
    </svg>
  );
}

export function LogoMark({ size = 32, variant = "gradient" }: { size?: number; variant?: "gradient" | "light" }) {
  return (
    <span
      className={cn("inline-grid shrink-0 place-items-center", variant === "gradient" ? "oc-gradient" : "bg-white/20")}
      style={{ width: size, height: size, borderRadius: Math.round(size * 0.22), color: PAPER }}
    >
      <Mark size={size * 0.72} />
    </span>
  );
}

export function Logo({
  size = 32,
  variant = "gradient",
  className,
}: {
  size?: number;
  variant?: "gradient" | "light";
  className?: string;
}) {
  return (
    <span className={cn("flex items-center gap-2.5 text-lg font-extrabold tracking-tight", className)}>
      <LogoMark size={size} variant={variant} />
      {variant === "light" ? <span className="text-white">{tr("ui.hycanvas")}</span> : <span className="oc-gradient-text">{tr("ui.hycanvas")}</span>}
    </span>
  );
}
