"use client";

import React, { createContext, useCallback, useContext, useEffect, useState } from "react";
import { apiFetch, getStoredToken } from "@/lib/api";
import {
  getStoredLanguage,
  setStoredLanguage,
  STUDIO_LANGUAGES,
  translate,
  type StudioLanguage,
  type TranslationKey,
} from "@/lib/i18n";

interface LanguageContextValue {
  lang: StudioLanguage;
  speechLang: string;
  setLang: (next: StudioLanguage, persistToServer?: boolean) => void;
  t: (key: TranslationKey | string, vars?: Record<string, string | number>) => string;
}

const LanguageContext = createContext<LanguageContextValue>({
  lang: "hinglish",
  speechLang: "hi-IN",
  setLang: () => {},
  t: (k, vars) => translate("hinglish", k, vars),
});

export function LanguageProvider({ children }: { children: React.ReactNode }) {
  const [lang, setLangState] = useState<StudioLanguage>("hinglish");

  useEffect(() => {
    const initial = getStoredLanguage();
    setLangState(initial);
    document.documentElement.lang = initial === "english" ? "en" : "hi";
  }, []);

  const setLang = useCallback((next: StudioLanguage, persistToServer = true) => {
    setLangState(next);
    setStoredLanguage(next);
    if (typeof document !== "undefined") {
      document.documentElement.lang = next === "english" ? "en" : "hi";
    }
    if (persistToServer && getStoredToken()) {
      apiFetch("/api/auth/language", {
        method: "PUT",
        body: JSON.stringify({ language: next }),
      }).catch(() => {});
    }
  }, []);

  const t = useCallback(
    (key: TranslationKey | string, vars?: Record<string, string | number>) => translate(lang, key, vars),
    [lang]
  );

  const speechLang = STUDIO_LANGUAGES.find((l) => l.id === lang)?.speechLang || "hi-IN";

  return (
    <LanguageContext.Provider value={{ lang, speechLang, setLang, t }}>
      {children}
    </LanguageContext.Provider>
  );
}

export function useLanguage() {
  return useContext(LanguageContext);
}
