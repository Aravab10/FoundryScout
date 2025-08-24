import { useEffect, useState } from "react";

const API = process.env.NEXT_PUBLIC_API_BASE || "http://localhost:8000";

type EventItem = {
  id: string;
  title: string;
  url: string;
  snippet?: string;
  source: string;
  source_type: string;
  company_name?: string;
  event_type?: string;
  published_at?: string;
  industry_tags?: string[];
  rationale?: string;
  hints?: any;
};

export default function Home() {
  const [q, setQ] = useState("AI infra");
  const [items, setItems] = useState<EventItem[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);

  const search = async () => {
    setLoading(true);
    const res = await fetch(`${API}/search?q=${encodeURIComponent(q)}`);
    const data = await res.json();
    setItems(data.items || []);
    setTotal(data.total || 0);
    setLoading(false);
  };

  useEffect(() => { search(); }, []);

  return (
    <main className="min-h-screen p-6">
      <h1 className="text-3xl font-bold mb-2">FoundryScout</h1>
      <p className="text-gray-600 mb-4">Discovery from fragmented public signals</p>

      <div className="flex gap-2 mb-4">
        <input className="border rounded px-3 py-2 w-full" value={q} onChange={e=>setQ(e.target.value)} placeholder="Search signals (e.g., AI agents for support)" />
        <button onClick={search} className="px-4 py-2 rounded bg-black text-white">Search</button>
      </div>

      {loading && <div>Loading...</div>}
      {!loading && <div className="text-sm text-gray-500 mb-2">{total} results</div>}

      <div className="grid gap-4">
        {items.map(it => (
          <a key={it.id} href={it.url} target="_blank" className="block border rounded p-4 hover:shadow">
            <div className="flex items-center justify-between">
              <h3 className="font-semibold text-lg">{it.title}</h3>
              <span className="text-xs text-gray-500">{it.source}</span>
            </div>
            {it.company_name && <div className="text-sm text-gray-600">{it.company_name}</div>}
            {it.snippet && <p className="text-sm mt-2 text-gray-800">{it.snippet}</p>}
            {it.rationale && <p className="text-sm mt-2 text-gray-700 italic">{it.rationale}</p>}
            {it.industry_tags && <div className="mt-2 flex gap-2 flex-wrap">
              {it.industry_tags.map(t => <span key={t} className="text-xs border rounded-full px-2 py-0.5">{t}</span>)}
            </div>}
          </a>
        ))}
      </div>
    </main>
  )
}
