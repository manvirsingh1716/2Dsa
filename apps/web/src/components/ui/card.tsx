/**
 * Card component - Container for content sections.
 */
import React from 'react';

interface CardProps extends React.HTMLAttributes<HTMLDivElement> {}

export const Card = React.forwardRef<HTMLDivElement, CardProps>(
  ({ className = '', ...props }, ref) => (
    <div
      ref={ref}
      className={`bg-slate-800 border border-purple-500/50 rounded-lg ${className}`}
      {...props}
    />
  )
);

Card.displayName = 'Card';
