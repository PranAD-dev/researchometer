import { useState } from "react";
import type { Provider } from "../api/types";
import { DEFAULT_MODELS, loadByok, saveByok } from "../lib/byok";

interface Props {
  onClose: () => void;
  onSaved: () => void;
}

export function KeySettings({ onClose, onSaved }: Props) {
  const [cfg, setCfg] = useState(loadByok());

  function setProvider(provider: Provider) {
    setCfg({ ...cfg, provider, model: DEFAULT_MODELS[provider] });
  }

  function save() {
    saveByok(cfg);
    onSaved();
    onClose();
  }

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal" onClick={(e) => e.stopPropagation()}>
        <h2>Bring your own key</h2>
        <p className="hint">
          Your key is stored only in this browser and sent per request. It powers every
          explanation and citation summary with the model you choose.
        </p>

        <div className="field">
          <label>Provider</label>
          <select value={cfg.provider} onChange={(e) => setProvider(e.target.value as Provider)}>
            <option value="anthropic">Anthropic (Claude)</option>
            <option value="openai">OpenAI</option>
            <option value="google">Google (Gemini)</option>
          </select>
        </div>

        <div className="field">
          <label>Model</label>
          <input value={cfg.model} onChange={(e) => setCfg({ ...cfg, model: e.target.value })} />
        </div>

        <div className="field">
          <label>API key</label>
          <input
            type="password"
            placeholder="sk-…"
            value={cfg.apiKey}
            onChange={(e) => setCfg({ ...cfg, apiKey: e.target.value })}
          />
        </div>

        <div className="actions">
          <button className="btn ghost" onClick={onClose}>
            Cancel
          </button>
          <button className="btn" onClick={save} disabled={!cfg.apiKey.trim()}>
            Save key
          </button>
        </div>
      </div>
    </div>
  );
}
