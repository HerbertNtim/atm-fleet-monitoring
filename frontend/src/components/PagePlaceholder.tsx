import type { LucideIcon } from "lucide-react";

interface PagePlaceholderProps {
  title: string;
  description: string;
  icon: LucideIcon;
}

export function PagePlaceholder({
  title,
  description,
  icon: Icon,
}: PagePlaceholderProps) {
  return (
    <section className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-slate-100">
          {title}
        </h1>

        <p className="mt-1 text-sm text-slate-400">
          {description}
        </p>
      </div>

      <div className="flex min-h-[360px] flex-col items-center justify-center rounded-xl border border-dashed border-slate-700 bg-[#f8f6ef] px-6 text-center">
        <div className="mb-4 flex h-14 w-14 items-center justify-center rounded-2xl bg-yellow-100 text-yellow-800">
          <Icon size={28} strokeWidth={1.7} />
        </div>

        <h2 className="text-lg font-semibold text-slate-800">
          {title}
        </h2>

        <p className="mt-2 max-w-md text-sm leading-relaxed text-slate-500">
          {description}
        </p>

        <span className="mt-5 rounded-full bg-slate-100 px-3 py-1 text-xs font-medium text-slate-600">
          Coming in a future development stage
        </span>
      </div>
    </section>
  );
}
