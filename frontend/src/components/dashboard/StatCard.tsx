import type { LucideIcon } from "lucide-react";

interface StatCardProps {
  title: string;
  value: number;
  description: string;
  icon: LucideIcon;
  iconBackground: string;
  iconColor: string;
  valueColor?: string;
}

export function StatCard({
  title,
  value,
  description,
  icon: Icon,
  iconBackground,
  iconColor,
  valueColor = "text-slate-900",
}: StatCardProps) {
  return (
    <article className="rounded-xl border border-slate-200 bg-[#f8f6ef] p-5 shadow-sm transition-shadow hover:shadow-md">
      <div className="flex items-start justify-between">
        <div>
          <p className="text-sm font-medium text-slate-500">{title}</p>

          <p className={`mt-3 text-3xl font-bold tracking-tight ${valueColor}`}>
            {value}
          </p>
        </div>

        <div
          className={`flex h-11 w-11 items-center justify-center rounded-xl ${iconBackground} ${iconColor}`}
        >
          <Icon size={21} strokeWidth={1.9} />
        </div>
      </div>

      <p className="mt-4 text-xs text-slate-500">{description}</p>
    </article>
  );
}
