import React from "react";

interface SpotlightCardProps extends React.HTMLAttributes<HTMLElement> {
  as?: React.ElementType;
  children: React.ReactNode;
  spotlightColor?: string;
  spotlightSize?: number;
  className?: string;
  shineBorder?: boolean;
  bento?: boolean;
  bracket?: boolean;
}

export const SpotlightCard: React.FC<SpotlightCardProps> = ({
  as: Component = "div",
  children,
  spotlightColor: _spotlightColor,
  spotlightSize: _spotlightSize,
  className = "",
  shineBorder: _shineBorder,
  bento = false,
  bracket: _bracket,
  style = {},
  ...props
}) => {
  const resolvedClassName = [
    bento ? "svara-bento-card" : "svara-card",
    className,
  ]
    .filter(Boolean)
    .join(" ");

  return (
    <Component className={resolvedClassName} style={style} {...props}>
      {children}
    </Component>
  );
};
