import { createContext, useContext, useEffect, useState, type ReactNode } from "react";

export type ThemeMode = "Dark" | "Light" | "System";

interface ThemeContextValue {
  mode: ThemeMode;
  setMode: (mode: ThemeMode) => void;
}

const ThemeContext = createContext<ThemeContextValue>({ mode: "Dark", setMode: () => {} });

export function ThemeProvider({ children }: { children: ReactNode }) {
  const [mode, setModeState] = useState<ThemeMode>(() => {
    const saved = localStorage.getItem("phishlens_theme");
    return saved === "Light" || saved === "System" ? saved : "Dark";
  });

  const setMode = (next: ThemeMode) => {
    setModeState(next);
    localStorage.setItem("phishlens_theme", next);
  };

  useEffect(() => {
    const apply = () => {
      const resolved =
        mode === "System"
          ? window.matchMedia("(prefers-color-scheme: light)").matches
            ? "light"
            : "dark"
          : mode.toLowerCase();
      document.documentElement.setAttribute("data-theme", resolved);
    };
    apply();
    const mq = window.matchMedia("(prefers-color-scheme: light)");
    mq.addEventListener("change", apply);
    return () => mq.removeEventListener("change", apply);
  }, [mode]);

  return <ThemeContext.Provider value={{ mode, setMode }}>{children}</ThemeContext.Provider>;
}

export const useTheme = () => useContext(ThemeContext);
