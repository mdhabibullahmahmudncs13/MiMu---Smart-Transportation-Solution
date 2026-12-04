"use client";

import React, { useEffect, useId, useRef } from "react";

interface ModalDialogProps {
  open: boolean;
  title: string;
  onClose: () => void;
  children: React.ReactNode;
}

/**
 * Accessible native <dialog> modal following modern-web-guidance:
 * - Uses showModal() for browser-managed inertness, focus containment, Esc handling, and focus restoration.
 * - Omits redundant role="dialog" / aria-modal="true" and manual focus traps.
 */
export function ModalDialog({
  open,
  title,
  onClose,
  children,
}: ModalDialogProps) {
  const dialogRef = useRef<HTMLDialogElement>(null);
  const titleId = useId();
  const pressedOutsideRef = useRef(false);

  useEffect(() => {
    const dialog = dialogRef.current;
    if (!dialog) return;

    if (open && !dialog.open) {
      dialog.showModal();
    } else if (!open && dialog.open) {
      dialog.close();
    }
  }, [open]);

  const isOutside = (e: React.PointerEvent<HTMLDialogElement>) => {
    const dialog = dialogRef.current;
    if (!dialog) return false;
    const r = dialog.getBoundingClientRect();
    return (
      e.clientX < r.left ||
      e.clientX > r.right ||
      e.clientY < r.top ||
      e.clientY > r.bottom
    );
  };

  return (
    <dialog
      ref={dialogRef}
      aria-labelledby={titleId}
      {...({ closedby: "any" } as any)}
      onClose={() => {
        if (dialogRef.current) {
          dialogRef.current.returnValue = "";
        }
        onClose();
      }}
      onPointerDown={(e) => {
        pressedOutsideRef.current = isOutside(e);
      }}
      onPointerUp={(e) => {
        if (
          !("closedBy" in HTMLDialogElement.prototype) &&
          pressedOutsideRef.current &&
          isOutside(e)
        ) {
          dialogRef.current?.close();
        }
        pressedOutsideRef.current = false;
      }}
      className="w-[min(92dvw,28rem)] rounded-md bg-canvas border border-hairline shadow-card-float p-6 text-ink m-auto"
    >
      <div className="space-y-4">
        <h1
          id={titleId}
          className="text-xl font-semibold text-ink tracking-[-0.18px]"
        >
          {title}
        </h1>
        {children}
      </div>
    </dialog>
  );
}
