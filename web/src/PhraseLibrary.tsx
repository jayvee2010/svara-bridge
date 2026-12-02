import React, { useRef, useState } from "react";
import {
  SavedPhrase,
  readSavedPhrases,
  addSavedPhrase,
  togglePhraseFavorite,
  deleteSavedPhrase,
} from "./profile";
import { Playback, speakQuickText } from "./audio";
import { SpotlightCard } from "./SpotlightCard";
import { Magnet } from "./Magnet";
import { Navigation } from "./Navigation";
import { Footer } from "./Footer";
import type { PlaybackGate } from "./playbackGate";
import type { Credentials } from "./relay";
import { useSwitch } from "./useSwitch";
import { useDialogFocusTrap } from "./modalFocus";

interface PhraseLibraryProps {
  onSelectPhrase?: (text: string) => void;
  standalone?: boolean;
  gate?: PlaybackGate;
  playback?: Playback;
  credentials?: Credentials | null;
}

const categoryBadgeStyle: React.CSSProperties = {
  display: "inline-block",
  fontSize: "0.68rem",
  fontWeight: 700,
  color: "var(--ink-strong)",
  background: "var(--ice-mint)",
  border: "1px solid var(--border-strong)",
  borderRadius: "9999px",
  padding: "0.2rem 0.65rem",
  textTransform: "uppercase",
  letterSpacing: "0.08em",
};

export const PhraseLibrary: React.FC<PhraseLibraryProps> = ({
  onSelectPhrase,
  standalone = true,
  gate,
  playback,
  credentials,
}) => {
  const [phrases, setPhrases] = useState<SavedPhrase[]>(() => readSavedPhrases());
  const [search, setSearch] = useState("");
  const [category, setCategory] = useState<string>("All");
  const [newText, setNewText] = useState("");
  const [newCategory, setNewCategory] = useState<SavedPhrase["category"]>("Everyday");
  const [newTranslation, setNewTranslation] = useState("");
  const [showAdd, setShowAdd] = useState(false);
  const [scan, setScan] = useState(false);
  const [speakingId, setSpeakingId] = useState<string | null>(null);
  const [notice, setNotice] = useState("");
  const [errorNotice, setErrorNotice] = useState("");
  const addDialogRef = useRef<HTMLDivElement>(null);

  useSwitch(standalone && scan, 2000);
  useDialogFocusTrap(showAdd, addDialogRef, () => setShowAdd(false));

  const categories = ["All", "Favorites", "Everyday", "Healthcare", "Assistance", "Questions", "Personal"];

  const filtered = phrases.filter((phrase) => {
    const matchesSearch =
      phrase.text.toLowerCase().includes(search.toLowerCase()) ||
      (phrase.translation && phrase.translation.toLowerCase().includes(search.toLowerCase()));
    if (!matchesSearch) return false;
    if (category === "All") return true;
    if (category === "Favorites") return phrase.favorite;
    return phrase.category === category;
  });

  const handleSpeak = async (phrase: SavedPhrase) => {
    setErrorNotice("");
    setSpeakingId(phrase.id);
    try {
      await speakQuickText(phrase.text, { gate, playback, credentials });
    } catch (error) {
      if (!(error instanceof DOMException && error.name === "AbortError")) {
        setErrorNotice(error instanceof Error ? error.message : "Could not speak this phrase aloud.");
      }
    } finally {
      setSpeakingId(current => (current === phrase.id ? null : current));
    }
  };

  const handleAdd = (e: React.FormEvent) => {
    e.preventDefault();
    if (!newText.trim()) return;
    const updated = addSavedPhrase(newText, newCategory, newTranslation.trim() || undefined);
    setPhrases(updated);
    setNewText("");
    setNewTranslation("");
    setShowAdd(false);
    setNotice("New phrase added.");
    setTimeout(() => setNotice(""), 3000);
  };

  const handleToggleFavorite = (id: string) => {
    setPhrases(togglePhraseFavorite(id));
  };

  const handleDelete = (id: string) => {
    setPhrases(deleteSavedPhrase(id));
    setNotice("Phrase removed.");
    setTimeout(() => setNotice(""), 3000);
  };

  const content = (
    <main id={standalone ? "main-content" : undefined} tabIndex={standalone ? -1 : undefined}>
      <div className="svara-page-header">
        <div>
          <div className="svara-kicker-row">
            <span className="font-mono svara-kicker-label">QUICK COMMUNICATION LIBRARY</span>
          </div>
          <h1>Saved Phrases</h1>
          <p style={{ margin: 0, maxWidth: "38rem" }}>
            Tap any phrase to speak it aloud through the playback gate, insert into Private Review, or select with a single switch.
          </p>
        </div>

        <Magnet>
          <button
            type="button"
            className="primary"
            data-scan
            onClick={() => setShowAdd(!showAdd)}
          >
            {showAdd ? "Close form" : "+ Add phrase"}
          </button>
        </Magnet>
      </div>

      {notice && <p role="status" style={{ color: "var(--status-success)", fontWeight: 600 }}>{notice}</p>}
      {errorNotice && <p role="alert">{errorNotice}</p>}

      {showAdd && (
        <div
          style={{
            position: "fixed",
            inset: 0,
            backgroundColor: "var(--surface-overlay)",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            zIndex: 9995,
            padding: "1rem",
            overflowY: "auto",
          }}
          role="dialog"
          aria-modal="true"
          aria-labelledby="add-phrase-title"
          ref={addDialogRef}
        >
          <SpotlightCard
            bracket
            style={{
              width: "100%",
              maxWidth: "34rem",
              background: "var(--surface-card)",
              border: "1px solid var(--border-strong)",
              borderRadius: "var(--radius-lg)",
              padding: "1.5rem",
              boxShadow: "var(--shadow-elevated)",
              margin: "auto",
            }}
          >
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: "0.75rem", marginBottom: "1rem" }}>
              <h2 id="add-phrase-title" style={{ margin: 0 }}>Create a personal phrase</h2>
              <button
                type="button"
                className="svara-icon-btn"
                aria-label="Close"
                onClick={() => setShowAdd(false)}
              >
                ✕
              </button>
            </div>
            <form onSubmit={handleAdd}>
              <label>
                Phrase in Hindi, Hinglish, or English
                <input
                  type="text"
                  required
                  value={newText}
                  onChange={e => setNewText(e.target.value)}
                  placeholder="उदा. मुझे थोड़ा पानी चाहिए।"
                />
              </label>

              <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(180px, 1fr))", gap: "1rem" }}>
                <label>
                  Category
                  <select value={newCategory} onChange={e => setNewCategory(e.target.value as any)}>
                    <option value="Everyday">Everyday</option>
                    <option value="Healthcare">Healthcare</option>
                    <option value="Assistance">Assistance</option>
                    <option value="Questions">Questions</option>
                    <option value="Personal">Personal</option>
                  </select>
                </label>

                <label>
                  Meaning / Translation (optional)
                  <input
                    type="text"
                    value={newTranslation}
                    onChange={e => setNewTranslation(e.target.value)}
                    placeholder="e.g. I need some water."
                  />
                </label>
              </div>

              <div className="actions">
                <Magnet>
                  <button type="submit" className="primary">Save to library</button>
                </Magnet>
                <button type="button" onClick={() => setShowAdd(false)}>Cancel</button>
              </div>
            </form>
          </SpotlightCard>
        </div>
      )}

      <div style={{ display: "grid", gap: "0.9rem" }}>
        <input
          type="search"
          value={search}
          onChange={e => setSearch(e.target.value)}
          placeholder="Search Hindi phrases or English translations…"
          aria-label="Search phrases"
        />

        <div className="svara-segmented">
          {categories.map(cat => (
            <button
              key={cat}
              type="button"
              onClick={() => setCategory(cat)}
              aria-pressed={category === cat}
              className={`svara-segmented-tab ${category === cat ? "is-active" : ""}`.trim()}
            >
              {cat}
            </button>
          ))}
        </div>
      </div>

      <div className="svara-bento-grid">
        {filtered.length === 0 ? (
          <p style={{ gridColumn: "1 / -1", color: "var(--text-muted)", textAlign: "center", padding: "2rem 0" }}>
            No phrases found in this category.
          </p>
        ) : (
          filtered.map(phrase => {
            const isSpeaking = speakingId === phrase.id;
            return (
              <SpotlightCard
                key={phrase.id}
                bento
                bracket
                shineBorder={phrase.favorite}
                style={{ height: "100%" }}
              >
                <div style={{ display: "flex", flexDirection: "column", gap: "0.75rem", height: "100%" }}>
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: "0.5rem" }}>
                    <span className="font-mono" style={categoryBadgeStyle}>
                      {phrase.category}
                    </span>

                    <button
                      type="button"
                      onClick={() => handleToggleFavorite(phrase.id)}
                      aria-label={phrase.favorite ? "Unmark favorite" : "Mark favorite"}
                      className="svara-icon-btn"
                      style={{
                        color: phrase.favorite ? "var(--sos-text)" : "var(--text-muted)",
                        fontSize: "1.2rem",
                      }}
                    >
                      {phrase.favorite ? "★" : "☆"}
                    </button>
                  </div>

                  <div className="svara-bento-well" style={{ padding: "0.9rem 1rem" }}>
                    <p lang="hi" style={{ fontSize: "1.12rem", fontWeight: 700, color: "var(--text-strong)", margin: 0 }}>
                      {phrase.text}
                    </p>
                    {phrase.translation && (
                      <p style={{ fontSize: "0.84rem", color: "var(--text-secondary)", margin: "0.3rem 0 0" }}>
                        {phrase.translation}
                      </p>
                    )}
                  </div>

                  <div className="svara-card-action-row">
                    <button
                      type="button"
                      className="primary"
                      data-scan
                      onClick={() => void handleSpeak(phrase)}
                      style={{ minHeight: "42px", padding: "0.45rem 0.95rem", fontSize: "0.84rem" }}
                    >
                      {isSpeaking ? "Speaking aloud…" : "Speak aloud"}
                    </button>

                    {onSelectPhrase ? (
                      <button
                        type="button"
                        data-scan
                        onClick={() => onSelectPhrase(phrase.text)}
                        style={{ minHeight: "42px", padding: "0.45rem 0.95rem", fontSize: "0.84rem" }}
                      >
                        Insert in message
                      </button>
                    ) : (
                      <button
                        type="button"
                        data-scan
                        onClick={() => {
                          void navigator.clipboard?.writeText(phrase.text);
                          setNotice("Copied to clipboard.");
                          setTimeout(() => setNotice(""), 2000);
                        }}
                        style={{ minHeight: "42px", padding: "0.45rem 0.95rem", fontSize: "0.84rem" }}
                      >
                        Copy text
                      </button>
                    )}

                    <button
                      type="button"
                      onClick={() => handleDelete(phrase.id)}
                      className="svara-text-btn"
                    >
                      Delete
                    </button>
                  </div>
                </div>
              </SpotlightCard>
            );
          })
        )}
      </div>

      {standalone && (
        <div className="actions">
          <button type="button" data-scan aria-pressed={scan} onClick={() => setScan(!scan)}>
            {scan ? "Pause scanning" : "Start switch scanning"}
          </button>
        </div>
      )}
    </main>
  );

  if (!standalone) return content;

  return (
    <>
      <Navigation activeRoute="/phrases" />
      {content}
      <Footer />
    </>
  );
};
