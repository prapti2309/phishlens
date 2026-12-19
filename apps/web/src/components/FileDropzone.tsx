import { useRef, useState, type DragEvent } from "react";

interface FileDropzoneProps {
  id: string;
  accept: string;
  label: string;
  hint: string;
  maxBytes?: number;
  file: File | null;
  onFileChange: (file: File | null) => void;
  disabled?: boolean;
}

function formatBytes(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

export function FileDropzone({
  id,
  accept,
  label,
  hint,
  maxBytes = 5 * 1024 * 1024,
  file,
  onFileChange,
  disabled = false,
}: FileDropzoneProps) {
  const inputRef = useRef<HTMLInputElement | null>(null);
  const [dragOver, setDragOver] = useState(false);
  const [localError, setLocalError] = useState<string | null>(null);

  const validateAndSelect = (next: File | null) => {
    setLocalError(null);
    if (!next) {
      onFileChange(null);
      return;
    }
    if (next.size > maxBytes) {
      setLocalError(`File exceeds ${formatBytes(maxBytes)} limit.`);
      return;
    }
    onFileChange(next);
  };

  const handleDrop = (e: DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    setDragOver(false);
    if (disabled) return;
    const dropped = e.dataTransfer.files?.[0] || null;
    validateAndSelect(dropped);
  };

  return (
    <div>
      <label className="pl-label" htmlFor={id}>{label}</label>
      <input
        ref={inputRef}
        id={id}
        type="file"
        accept={accept}
        disabled={disabled}
        style={{ display: "none" }}
        onChange={(e) => validateAndSelect(e.target.files?.[0] || null)}
      />

      <div
        role="button"
        tabIndex={disabled ? -1 : 0}
        aria-label={label}
        onClick={() => !disabled && inputRef.current?.click()}
        onKeyDown={(e) => {
          if (!disabled && (e.key === "Enter" || e.key === " ")) {
            e.preventDefault();
            inputRef.current?.click();
          }
        }}
        onDragOver={(e) => {
          e.preventDefault();
          if (!disabled) setDragOver(true);
        }}
        onDragLeave={() => setDragOver(false)}
        onDrop={handleDrop}
        className="pl-well"
        style={{
          borderStyle: "dashed",
          borderWidth: 1.5,
          borderColor: dragOver ? "var(--accent)" : "var(--border)",
          padding: 20,
          textAlign: "center",
          cursor: disabled ? "not-allowed" : "pointer",
        }}
      >
        {!file ? (
          <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 6 }}>
            <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="var(--accent)" strokeWidth="2">
              <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
              <polyline points="17 8 12 3 7 8" />
              <line x1="12" y1="3" x2="12" y2="15" />
            </svg>
            <div style={{ fontWeight: 600 }}>Click to upload or drag and drop</div>
            <div style={{ fontSize: 12, color: "var(--muted)" }}>{hint}</div>
          </div>
        ) : (
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 12, flexWrap: "wrap", textAlign: "left" }}>
            <div>
              <div style={{ fontWeight: 600, wordBreak: "break-all" }}>{file.name}</div>
              <div style={{ fontSize: 12, color: "var(--muted)" }}>{formatBytes(file.size)}</div>
            </div>
            <div style={{ display: "flex", gap: 8 }}>
              <button
                type="button"
                className="pl-btn pl-btn-sm"
                onClick={(e) => {
                  e.stopPropagation();
                  inputRef.current?.click();
                }}
              >
                Change
              </button>
              <button
                type="button"
                className="pl-btn pl-btn-danger pl-btn-sm"
                onClick={(e) => {
                  e.stopPropagation();
                  if (inputRef.current) inputRef.current.value = "";
                  validateAndSelect(null);
                }}
              >
                Remove
              </button>
            </div>
          </div>
        )}
      </div>

      {localError && (
        <div className="pl-alert pl-alert-danger" style={{ marginTop: 10 }}>
          {localError}
        </div>
      )}
    </div>
  );
}
