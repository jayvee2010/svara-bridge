import React from "react";

interface MagnetProps extends React.HTMLAttributes<HTMLDivElement> {
  children: React.ReactNode;
  padding?: number;
  magnetStrength?: number;
  active?: boolean;
}

export const Magnet: React.FC<MagnetProps> = ({
  children,
  padding: _padding,
  magnetStrength: _magnetStrength,
  active: _active,
  className = "",
  style = {},
  ...props
}) => {
  return (
    <div className={className} style={{ display: "inline-flex", ...style }} {...props}>
      {children}
    </div>
  );
};
