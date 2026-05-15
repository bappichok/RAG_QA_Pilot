import { FileCode2, TestTube2, FileText, Bug, Cpu } from 'lucide-react';

interface SourceFilterProps {
  selected: string[] | null;
  onChange: (filter: string[] | null) => void;
}

const COLLECTIONS = [
  { id: 'selenium_code', label: 'Selenium', icon: FileCode2, color: 'text-violet-400', bg: 'bg-violet-500/20' },
  { id: 'playwright_code', label: 'Playwright', icon: FileCode2, color: 'text-purple-400', bg: 'bg-purple-500/20' },
  { id: 'vwo_testcases', label: 'Test Cases', icon: TestTube2, color: 'text-emerald-400', bg: 'bg-emerald-500/20' },
  { id: 'vwo_docs', label: 'VWO Docs', icon: FileText, color: 'text-blue-400', bg: 'bg-blue-500/20' },
  { id: 'vwo_bugs', label: 'JIRA Bugs', icon: Bug, color: 'text-amber-400', bg: 'bg-amber-500/20' },
];

export default function SourceFilter({ selected, onChange }: SourceFilterProps) {
  const isAuto = selected === null;

  const toggleCollection = (id: string) => {
    if (isAuto) {
      // Switch from auto to manual with just this one selected
      onChange([id]);
      return;
    }

    const current = selected || [];
    if (current.includes(id)) {
      const next = current.filter(c => c !== id);
      if (next.length === 0) {
        onChange(null); // Go back to auto
      } else {
        onChange(next);
      }
    } else {
      onChange([...current, id]);
    }
  };

  return (
    <div className="space-y-2">
      <h3 className="text-xs font-semibold text-gray-400 uppercase tracking-wider px-1">
        Source Filter
      </h3>

      {/* Auto mode button */}
      <button
        onClick={() => onChange(null)}
        className={`w-full flex items-center gap-2 px-3 py-2 rounded-lg text-sm transition-all ${
          isAuto
            ? 'bg-emerald-50 border border-emerald-200 text-emerald-700'
            : 'bg-white border border-gray-200 text-gray-500 hover:bg-gray-50'
        }`}
      >
        <Cpu className="w-4 h-4" />
        <span className="font-medium">Auto (AI Router)</span>
      </button>

      {/* Collection toggles */}
      <div className="space-y-1">
        {COLLECTIONS.map(({ id, label, icon: Icon, color, bg }) => {
          const active = !isAuto && (selected || []).includes(id);
          return (
            <button
              key={id}
              onClick={() => toggleCollection(id)}
              className={`w-full flex items-center gap-2 px-3 py-2 rounded-lg text-sm transition-all ${
                active
                  ? `${bg} border border-current ${color}`
                  : 'bg-transparent border border-transparent text-gray-500 hover:bg-gray-50 hover:text-gray-700'
              }`}
            >
              <Icon className="w-4 h-4" />
              <span>{label}</span>
            </button>
          );
        })}
      </div>
    </div>
  );
}
