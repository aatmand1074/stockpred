import { notFound } from "next/navigation";
import { StockDetail } from "./StockDetail";

interface Props {
  params: Promise<{ symbol: string }>;
}

export default async function StockPage({ params }: Props) {
  const { symbol } = await params;
  const sym = symbol.toUpperCase();
  const VALID = /^[A-Z0-9.]{1,20}$/;
  if (!VALID.test(sym)) notFound();
  return <StockDetail symbol={sym} />;
}

export function generateMetadata({ params }: Props) {
  return {
    title: `StockPred — Loading…`,
  };
}
