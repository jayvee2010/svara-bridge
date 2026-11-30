import React from "react";

interface DecryptedTextProps extends React.HTMLAttributes<HTMLSpanElement> {
  text: string;
  speed?: number;
  maxIterations?: number;
  sequential?: boolean;
  characters?: string;
  animateOnMount?: boolean;
  className?: string;
}

export const DecryptedText: React.FC<DecryptedTextProps> = ({
  text,
  speed: _speed,
  maxIterations: _maxIterations,
  sequential: _sequential,
  characters: _characters,
  animateOnMount: _animateOnMount,
  className = "",
  style = {},
  ...props
}) => {
  return (
    <span className={className} style={style} {...props}>
      {text}
    </span>
  );
};
