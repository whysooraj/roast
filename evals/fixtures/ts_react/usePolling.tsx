import { useEffect, useState } from "react";

export function usePolling(url: string, intervalMs: number) {
  const [data, setData] = useState<any>(null);
  const [count, setCount] = useState(0);

  useEffect(() => {
    const id = setInterval(async () => {
      const res = await fetch(url);
      const json = await res.json();
      setData(json);
      setCount(count + 1);
    }, intervalMs);
  }, [url]);

  return { data, count };
}
