export type Candle = {
  date: string;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
  ma50: number;
};

export type WeekPoint = {
  week: string;
  sentiment: number | null;
  headlines: number;
  ret: number | null;
};

export type Ticker = {
  symbol: string;
  name: string;
  last_close: number;
  ma50: number;
  above_ma50: boolean;
  sentiment_week: number | null;
  tone_positive: boolean;
  state: string;
  news_weeks: number;
  corr_same_week: number | null;
  series: Candle[];
  weekly: WeekPoint[];
};

export type NewsItem = {
  date: string;
  ticker: string;
  headline: string;
  source: string;
  sentiment: number;
};

export type Disclosure = {
  trades: number;
  members: number;
  median_lag_days: number;
  top: { ticker: string; buy: number; sell: number; total: number }[];
};

export type Dataset = {
  generated_at: string;
  window: { prices: string[]; news: string[] };
  headline: {
    corr_same_week: number;
    corr_next_week: number;
    headlines: number;
    ticker_weeks: number;
  };
  tickers: Ticker[];
  news: NewsItem[];
  disclosures: Disclosure & { monthly: { month: string; buy: number; sell: number }[] };
  narrative: {
    top_all: { term: string; count: number }[];
    top_positive: { term: string; count: number }[];
    top_negative: { term: string; count: number }[];
    term_split: { term: string; positive: number; negative: number; lean: number }[];
    labels: Record<string, number>;
    length: { by_label: Record<string, number>; histogram: { words: number; n: number }[] };
  };
  evidence: {
    ic_mean: number;
    ic_t: number;
    ic_weeks: number;
    ic_series: { week: string; ic: number }[];
    ls_total: number;
    ew_total: number;
    curve: { week: string; ls: number; ew: number }[];
    corr: Record<string, { same: number; next: number }>;
  };
};

export const STATE_LABEL: Record<string, string> = {
  "aligned-positive": "Both bullish",
  "aligned-negative": "Both bearish",
  "trend-only": "Trend only",
  "tone-only": "Tone only",
};

export const STATE_VERDICT: Record<string, { label: string; tone: "buy" | "hold" | "sell" }> = {
  "aligned-positive": { label: "BUY", tone: "buy" },
  "aligned-negative": { label: "SELL", tone: "sell" },
  "trend-only": { label: "HOLD", tone: "hold" },
  "tone-only": { label: "HOLD", tone: "hold" },
};
