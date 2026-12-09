"use client";

import { useCallback, useEffect, useState } from "react";
import { Plug, RefreshCw, ExternalLink } from "lucide-react";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import {
  Sheet,
  SheetContent,
  SheetDescription,
  SheetHeader,
  SheetTitle,
  SheetTrigger,
} from "@/components/ui/sheet";

type ToolkitConnection = {
  slug: string;
  name: string;
  is_connected: boolean;
  is_no_auth: boolean;
  logo?: string | null;
};

export function ConnectionsButton() {
  const [open, setOpen] = useState(false);
  const [loading, setLoading] = useState(false);
  const [busySlug, setBusySlug] = useState<string | null>(null);
  const [items, setItems] = useState<ToolkitConnection[]>([]);

  const loadConnections = useCallback(async () => {
    setLoading(true);
    try {
      const res = await fetch("/api/connections");
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      setItems((await res.json()) as ToolkitConnection[]);
    } catch {
      toast.error("Failed to load connections");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (open) void loadConnections();
  }, [open, loadConnections]);

  async function handleConnect(slug: string) {
    setBusySlug(slug);
    try {
      const res = await fetch(`/api/connections/${encodeURIComponent(slug)}/authorize`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ callback_url: window.location.href }),
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = (await res.json()) as { redirect_url?: string | null };
      if (data.redirect_url) {
        window.open(data.redirect_url, "_blank", "noopener,noreferrer");
        toast.info("Complete authorization in the opened tab, then refresh.");
      } else {
        toast.success(`${slug} ready`);
      }
    } catch {
      toast.error(`Failed to connect ${slug}`);
    } finally {
      setBusySlug(null);
    }
  }

  return (
    <Sheet open={open} onOpenChange={setOpen}>
      <SheetTrigger asChild>
        <Button variant="outline" size="sm" className="gap-1.5">
          <Plug className="h-3.5 w-3.5" />
          <span>Workspace & Apps</span>
        </Button>
      </SheetTrigger>
      <SheetContent className="w-[400px] overflow-y-auto sm:w-[440px]">
        <SheetHeader>
          <SheetTitle>Connected Apps</SheetTitle>
          <SheetDescription>
            Connect your Google Workspace and WhatsApp accounts via Composio.
          </SheetDescription>
        </SheetHeader>
        <div className="mt-4 flex justify-end">
          <Button
            variant="ghost"
            size="sm"
            onClick={() => void loadConnections()}
            disabled={loading}
          >
            <RefreshCw className={`mr-1.5 h-3.5 w-3.5 ${loading ? "animate-spin" : ""}`} />
            Refresh
          </Button>
        </div>
        <div className="mt-2 flex flex-col gap-2">
          {items.map((item) => (
            <div
              key={item.slug}
              className="flex items-center justify-between rounded-md border px-3 py-2 text-sm"
            >
              <div className="flex flex-col">
                <span className="font-medium">{item.name}</span>
                <span className="text-muted-foreground text-xs">{item.slug}</span>
              </div>
              {item.is_connected || item.is_no_auth ? (
                <span className="rounded bg-emerald-500/10 px-2 py-0.5 text-xs font-medium text-emerald-700">
                  Connected
                </span>
              ) : (
                <Button
                  size="sm"
                  variant="outline"
                  disabled={busySlug === item.slug}
                  onClick={() => void handleConnect(item.slug)}
                >
                  <span>Connect</span>
                  <ExternalLink className="ml-1 h-3 w-3" />
                </Button>
              )}
            </div>
          ))}
          {!loading && items.length === 0 && (
            <p className="text-muted-foreground text-sm">No toolkits returned.</p>
          )}
        </div>
      </SheetContent>
    </Sheet>
  );
}
