import * as React from "react";
import { clsx } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: any[]) {
  return twMerge(clsx(inputs));
}

export interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: "default" | "destructive" | "outline" | "secondary" | "ghost";
}

export function Button({ className, variant = "default", disabled, ...props }: ButtonProps) {
  const base = "inline-flex items-center justify-center rounded-md text-sm font-medium transition-colors disabled:opacity-50 disabled:pointer-events-none";
  const variants: Record<string, string> = {
    default: "bg-[#3b63f3] text-white hover:bg-[#3354d4]",
    destructive: "bg-red-500 text-white hover:bg-red-600",
    outline: "border border-gray-200 bg-white hover:bg-gray-50",
    secondary: "bg-gray-100 text-gray-900 hover:bg-gray-200",
    ghost: "text-gray-600 hover:bg-gray-100",
  };
  return (
    <button className={cn(base, variants[variant], className)} disabled={disabled} {...props} />
  );
}

export interface CardProps extends React.HTMLAttributes<HTMLDivElement> {}
export function Card({ className, ...props }: CardProps) {
  return <div className={cn("border rounded-xl bg-white p-6 shadow-sm", className)} {...props} />;
}
export function CardHeader({ className, ...props }: any) {
  return <div className={cn("flex items-center gap-2 mb-4", className)} {...props} />;
}
export function CardTitle({ className, ...props }: any) {
  return <h3 className={cn("text-lg font-semibold text-gray-900", className)} {...props} />;
}
export function CardContent({ className, ...props }: any) {
  return <div className={cn(className)} {...props} />;
}
export function CardFooter({ className, ...props }: any) {
  return <div className={cn("mt-4 flex items-center gap-2", className)} {...props} />;
}

export interface InputProps extends React.InputHTMLAttributes<HTMLInputElement> {}
export function Input({ className, ...props }: InputProps) {
  return (
    <input className={cn("flex h-9 w-full rounded-md border border-gray-200 bg-white px-3 py-1 text-sm outline-none focus:border-[#3b63f3] focus:ring-1 focus:ring-[#3b63f3]", className)} {...props} />
  );
}
export function Label({ className, ...props }: any) {
  return <label className={cn("text-sm font-medium text-gray-700 mb-1 block", className)} {...props} />;
}

export interface BadgeProps extends React.HTMLAttributes<HTMLSpanElement> {
  variant?: "default" | "success" | "warning" | "destructive" | "gray";
}
export function Badge({ className, variant = "default", ...props }: BadgeProps) {
  const variants: Record<string, string> = {
    default: "bg-blue-50 text-blue-700 border border-blue-100",
    success: "bg-green-50 text-green-700 border border-green-100",
    warning: "bg-amber-50 text-amber-700 border border-amber-100",
    destructive: "bg-red-50 text-red-700 border border-red-100",
    gray: "bg-gray-100 text-gray-600 border border-gray-200",
  };
  return (
    <span className={cn("inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold", variants[variant], className)} {...props} />
  );
}

export interface TableProps extends React.HTMLAttributes<HTMLTableElement> {}
export function Table({ className, ...props }: TableProps) {
  return (
    <div className="overflow-x-auto">
      <table className={cn("w-full text-sm", className)} {...props} />
    </div>
  );
}
export function Thead({ className, ...props }: any) {
  return <thead className={cn("border-b", className)} {...props} />;
}
export function Tbody({ className, ...props }: any) {
  return <tbody className={cn("divide-y", className)} {...props} />;
}
export function Tr({ className, ...props }: any) {
  return <tr className={cn("border-b hover:bg-gray-50", className)} {...props} />;
}
export function Th({ className, ...props }: any) {
  return <th className={cn("px-4 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider", className)} {...props} />;
}
export function Td({ className, ...props }: any) {
  return <td className={cn("px-4 py-3 text-gray-900", className)} {...props} />;
}

export function Avatar({ className, ...props }: any) {
  return <div className={cn("h-10 w-10 rounded-full bg-gray-100 flex items-center justify-center text-gray-600 font-semibold", className)} {...props} />;
}

export function Separator({ className, ...props }: any) {
  return <hr className={cn("my-4 h-px border-t border-gray-200", className)} {...props} />;
}

export function Spinner() {
  return (
    <svg className="animate-spin h-6 w-6 text-[#3b63f3]" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
    </svg>
  );
}

export function Textarea({ className, ...props }: React.TextareaHTMLAttributes<HTMLTextAreaElement>) {
  return <textarea className={cn("min-h-[80px] w-full rounded-md border border-gray-200 bg-white px-3 py-2 text-sm outline-none focus:border-[#3b63f3] focus:ring-1 focus:ring-[#3b63f3]", className)} {...props} />;
}