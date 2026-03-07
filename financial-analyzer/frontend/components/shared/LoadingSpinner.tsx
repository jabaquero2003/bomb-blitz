export default function LoadingSpinner({ label = "Processing..." }: { label?: string }) {
  return (
    <div className="flex flex-col items-center gap-3">
      <div className="w-10 h-10 border-4 border-slate-600 border-t-blue-400 rounded-full animate-spin" />
      <p className="text-slate-400 text-sm">{label}</p>
    </div>
  );
}
