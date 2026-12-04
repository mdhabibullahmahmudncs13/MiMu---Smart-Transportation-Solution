"use client";

import { useEffect, useRef, useState } from "react";
import { API_BASE_URL } from "@/lib/api";

declare global {
  interface Window {
    google?: {
      accounts: {
        id: {
          initialize: (config: Record<string, unknown>) => void;
          renderButton: (
            parent: HTMLElement,
            options: Record<string, unknown>
          ) => void;
          prompt: () => void;
        };
      };
    };
  }
}

interface GoogleSignInButtonProps {
  onToken: (idToken: string) => void;
  text?: "signin_with" | "signup_with" | "continue_with";
  disabled?: boolean;
}

export function GoogleSignInButton({
  onToken,
  text = "continue_with",
  disabled = false,
}: GoogleSignInButtonProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const [clientId, setClientId] = useState<string | null>(null);
  const [scriptLoaded, setScriptLoaded] = useState(false);
  // Stable ref for the callback so initialize() is never called twice
  const onTokenRef = useRef(onToken);
  useEffect(() => { onTokenRef.current = onToken; }, [onToken]);
  // Track whether GSI has already been initialized for this clientId
  const initializedRef = useRef(false);

  // Fetch Google Client ID from backend (once)
  useEffect(() => {
    fetch(`${API_BASE_URL}/api/v1/auth/google/client-id`)
      .then((r) => (r.ok ? r.json() : null))
      .then((data) => {
        if (data?.client_id) setClientId(data.client_id);
      })
      .catch(() => {});
  }, []);

  // Load GSI script (once clientId is known)
  useEffect(() => {
    if (!clientId) return;

    const existing = document.getElementById("google-gsi-script");
    if (existing) {
      setScriptLoaded(true);
      return;
    }

    const script = document.createElement("script");
    script.id = "google-gsi-script";
    script.src = "https://accounts.google.com/gsi/client";
    script.async = true;
    script.defer = true;
    script.onload = () => setScriptLoaded(true);
    document.head.appendChild(script);
  }, [clientId]);

  // Initialize GSI once and render button
  useEffect(() => {
    if (
      !scriptLoaded ||
      !clientId ||
      !containerRef.current ||
      !window.google ||
      initializedRef.current
    )
      return;

    initializedRef.current = true;

    window.google.accounts.id.initialize({
      client_id: clientId,
      callback: (response: { credential: string }) => {
        onTokenRef.current(response.credential);
      },
      auto_select: false,
    });

    window.google.accounts.id.renderButton(containerRef.current, {
      type: "standard",
      theme: "outline",
      size: "large",
      text,
      shape: "rectangular",
      logo_alignment: "left",
      width: containerRef.current.offsetWidth,
    });
  }, [scriptLoaded, clientId, text]);

  // If no client ID configured, don't render anything
  if (!clientId) return null;

  return (
    <div className={disabled ? "opacity-50 pointer-events-none" : ""}>
      <div ref={containerRef} className="w-full [&>div]:!w-full" />
    </div>
  );
}
