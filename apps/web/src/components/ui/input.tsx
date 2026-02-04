/**
 * Input component - Reusable text input with consistent styling.
 */
import React from 'react';

interface InputProps extends React.InputHTMLAttributes<HTMLInputElement> {}

export const Input = React.forwardRef<HTMLInputElement, InputProps>(
  ({ className = '', ...props }, ref) => (
    <input
      ref={ref}
      className={`w-full px-4 py-2 bg-slate-700 text-white border border-purple-400 rounded-lg focus:border-purple-500 focus:outline-none focus:ring-2 focus:ring-purple-500 placeholder-gray-400 ${className}`}
      {...props}
    />
  )
);

Input.displayName = 'Input';
