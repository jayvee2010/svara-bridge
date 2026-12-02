import { useEffect, useRef, useState } from "react";
import {
  IconActivity,
  IconAlert,
  IconDesk,
  IconLayers,
  IconMenu,
  IconMessage,
  IconMic,
  IconMoon,
  IconSliders,
  IconSun,
  IconWave,
} from "./Icons";

function readInitialTheme(): "light" | "dark" {
  try {
    const saved = localStorage.getItem("svara.theme");
    if (saved === "dark" || saved === "light") return saved;
  } catch {
    // ignore storage errors
  }
  return "light";
}

export function Navigation({ activeRoute }: { activeRoute: string }) {
  const [theme, setTheme] = useState<"light" | "dark">(readInitialTheme);
  const [moreOpen, setMoreOpen] = useState(false);
  const moreBtnRef = useRef<HTMLButtonElement>(null);

  useEffect(() => {
    const root = document.documentElement;
    root.classList.add("svara-theme-switching");
    root.setAttribute("data-theme", theme);
    try {
      localStorage.setItem("svara.theme", theme);
    } catch {
      // ignore storage errors
    }
    const timer = window.setTimeout(() => root.classList.remove("svara-theme-switching"), 20);
    return () => {
      clearTimeout(timer);
      root.classList.remove("svara-theme-switching");
    };
  }, [theme]);

  useEffect(() => {
    if (!moreOpen) return;
    const onKeyDown = (event: KeyboardEvent) => {
      if (event.key === "Escape") {
        event.preventDefault();
        setMoreOpen(false);
        moreBtnRef.current?.focus();
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [moreOpen]);

  const primaryRoutes = [
    { path: "/patient", label: "Communicate", mobileLabel: "Talk", Icon: IconMic },
    { path: "/phrases", label: "Phrases", mobileLabel: "Phrases", Icon: IconMessage },
    { path: "/decks", label: "Decks", mobileLabel: "Decks", Icon: IconLayers },
    { path: "/voice", label: "My Voice", mobileLabel: "Voice", Icon: IconWave },
  ];

  const secondaryRoutes = [
    { path: "/profile", label: "Profile", Icon: IconSliders },
    { path: "/desk", label: "Clinic Desk", Icon: IconDesk },
    { path: "/lab", label: "Test Lab", Icon: IconActivity },
  ];

  const allDesktopRoutes = [...primaryRoutes, ...secondaryRoutes];
  const sosActive = activeRoute === "/sos";

  const isRouteActive = (path: string) =>
    activeRoute === path || (path === "/patient" && (activeRoute === "/" || activeRoute === ""));

  return (
    <>
      <a
        href="#main-content"
        className="svara-skip-link"
        onClick={event => {
          const target = document.getElementById("main-content");
          if (target) {
            event.preventDefault();
            target.focus();
          }
        }}
      >
        Skip to main content
      </a>
      <header className="svara-top-nav-bar">
        <div className="svara-nav-inner">
          <a href="/patient" className="svara-brand" aria-label="SvaraBridge Home">
            <span className="svara-brand-mark" aria-hidden="true">
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none" strokeWidth="1.75" aria-hidden="true">
                <rect x="2.5" y="4.5" width="9" height="15" rx="2.5" fill="currentColor" />
                <circle cx="17" cy="12" r="4.5" fill="var(--accent-indicator)" />
              </svg>
            </span>
            <span className="svara-brand-text">
              <span className="svara-brand-name">SVARA</span>
              <span className="svara-brand-sub">BRIDGE</span>
            </span>
          </a>

          <nav className="svara-desktop-nav" aria-label="Main Navigation">
            {allDesktopRoutes.map(r => {
              const active = isRouteActive(r.path);
              const Icon = r.Icon;
              return (
                <a
                  key={r.path}
                  href={r.path}
                  className={`svara-nav-link ${active ? "active" : ""}`}
                  aria-current={active ? "page" : undefined}
                >
                  <Icon size={17} />
                  <span>{r.label}</span>
                </a>
              );
            })}
          </nav>

          <div className="svara-nav-actions">
            <button
              type="button"
              className="svara-theme-btn"
              aria-pressed={theme === "dark"}
              onClick={() => setTheme(t => (t === "dark" ? "light" : "dark"))}
            >
              {theme === "dark" ? <IconSun size={16} /> : <IconMoon size={16} />}
              <span>{theme === "dark" ? "Light Mode" : "Dark Mode"}</span>
            </button>

            <button
              ref={moreBtnRef}
              type="button"
              className="svara-mobile-more-btn"
              aria-expanded={moreOpen}
              aria-controls="mobile-more-menu"
              onClick={() => setMoreOpen(open => !open)}
            >
              <IconMenu size={16} />
              <span>More</span>
            </button>

            <a
              href="/sos"
              className={`svara-sos-nav-cta svara-desktop-only ${sosActive ? "active" : ""}`}
              aria-current={sosActive ? "page" : undefined}
            >
              <IconAlert size={16} />
              <span>SOS</span>
            </a>
          </div>
        </div>

        <div id="mobile-more-menu" className="svara-mobile-more-panel" hidden={!moreOpen}>
          <div className="svara-mobile-more-grid" role="navigation" aria-label="Secondary Clinical Routes">
            {secondaryRoutes.map(r => {
              const active = isRouteActive(r.path);
              const Icon = r.Icon;
              return (
                <a
                  key={r.path}
                  href={r.path}
                  className={`svara-nav-link ${active ? "active" : ""}`}
                  aria-current={active ? "page" : undefined}
                >
                  <Icon size={17} />
                  <span>{r.label}</span>
                </a>
              );
            })}
          </div>
        </div>
      </header>

      <nav className="svara-mobile-nav" aria-label="Mobile Navigation">
        {[
          ...primaryRoutes,
          { path: "/sos", label: "SOS", mobileLabel: "SOS", Icon: IconAlert },
        ].map(r => {
          const active = isRouteActive(r.path);
          const isSos = r.path === "/sos";
          const Icon = r.Icon;
          return (
            <a
              key={r.path}
              href={r.path}
              className={`svara-mobile-tab ${active ? "active" : ""} ${isSos ? "is-sos" : ""}`.trim()}
              aria-current={active ? "page" : undefined}
            >
              <span className="svara-tab-icon" aria-hidden="true">
                <Icon size={18} />
              </span>
              <span className="svara-tab-label">{r.mobileLabel}</span>
            </a>
          );
        })}
      </nav>
    </>
  );
}
