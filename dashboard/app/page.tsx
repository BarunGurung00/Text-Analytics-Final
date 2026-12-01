import fs from "fs";
import path from "path";
import Dashboard from "@/components/Dashboard";
import type { Dataset } from "@/lib/types";


function loadData(): Dataset {
  const candidates = [
    path.join(process.cwd(), "..", "data", "dashboard_data.json"),
    path.join(process.cwd(), "data", "dashboard_data.json"),
  ];
  for (const p of candidates) {
    if (fs.existsSync(p)) return JSON.parse(fs.readFileSync(p, "utf8"));
  }
  throw new Error("dashboard_data.json not found");
}

export default function Page({ searchParams }: { searchParams?: { tab?: string } }) {
  const data = loadData();
  return <Dashboard data={data} initialTab={searchParams?.tab ?? "Board"} />;
}
