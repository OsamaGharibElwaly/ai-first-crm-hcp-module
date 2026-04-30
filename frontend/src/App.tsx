import type { FormEvent } from "react";
import { useAppDispatch, useAppSelector } from "./app/hooks";
import {
  clearAIResponse,
  setChatInput,
  setMode,
  submitInteraction,
  updateFormField
} from "./features/interaction/interactionSlice";

export default function App() {
  const dispatch = useAppDispatch();
  const { mode, form, chatInput, aiResponse, isSubmitting, error } = useAppSelector(
    (state) => state.interaction
  );

  const onSubmit = async (event: FormEvent) => {
    event.preventDefault();
    await dispatch(submitInteraction());
  };

  return (
    <main className="page" data-testid="log-interaction-screen">
      <section className="card">
        <header className="header">
          <h1>Log Interaction</h1>
          <p>Capture structured details or chat with AI assistant.</p>
        </header>

        <div className="mode-toggle" data-testid="mode-toggle">
          <button
            type="button"
            className={mode === "form" ? "active" : ""}
            onClick={() => dispatch(setMode("form"))}
            data-testid="toggle-form-mode"
          >
            Form Mode
          </button>
          <button
            type="button"
            className={mode === "chat" ? "active" : ""}
            onClick={() => dispatch(setMode("chat"))}
            data-testid="toggle-chat-mode"
          >
            Chat Mode
          </button>
        </div>

        <form className="content" onSubmit={onSubmit}>
          {mode === "form" ? (
            <div className="grid" data-testid="structured-form-mode">
              <label>
                HCP Name
                <input
                  data-testid="input-hcp-name"
                  type="text"
                  value={form.hcpName}
                  onChange={(e) =>
                    dispatch(updateFormField({ field: "hcpName", value: e.target.value }))
                  }
                  required
                />
              </label>
              <label>
                Date
                <input
                  data-testid="input-date"
                  type="date"
                  value={form.date}
                  onChange={(e) =>
                    dispatch(updateFormField({ field: "date", value: e.target.value }))
                  }
                  required
                />
              </label>
              <label className="full">
                Notes
                <textarea
                  data-testid="input-notes"
                  value={form.notes}
                  onChange={(e) =>
                    dispatch(updateFormField({ field: "notes", value: e.target.value }))
                  }
                  rows={4}
                  required
                />
              </label>
              <label>
                Products
                <input
                  data-testid="input-products"
                  type="text"
                  value={form.products}
                  onChange={(e) =>
                    dispatch(updateFormField({ field: "products", value: e.target.value }))
                  }
                  required
                />
              </label>
              <label>
                Outcome
                <input
                  data-testid="input-outcome"
                  type="text"
                  value={form.outcome}
                  onChange={(e) =>
                    dispatch(updateFormField({ field: "outcome", value: e.target.value }))
                  }
                  required
                />
              </label>
            </div>
          ) : (
            <div className="chat" data-testid="chat-mode">
              <label>
                AI Assistant Input
                <textarea
                  data-testid="input-chat-message"
                  value={chatInput}
                  onChange={(e) => dispatch(setChatInput(e.target.value))}
                  rows={6}
                  placeholder="Ask AI assistant to help summarize or draft follow-up..."
                  required
                />
              </label>
            </div>
          )}

          <div className="actions">
            <button
              data-testid="submit-interaction"
              type="submit"
              disabled={isSubmitting}
            >
              {isSubmitting ? "Submitting..." : "Submit"}
            </button>
            <button
              data-testid="clear-ai-response"
              type="button"
              className="secondary"
              onClick={() => dispatch(clearAIResponse())}
            >
              Clear AI Response
            </button>
          </div>
        </form>

        <section className="response" data-testid="ai-response-panel">
          <h2>AI Response</h2>
          {error ? <p className="error">{error}</p> : null}
          <p>{aiResponse || "No response yet."}</p>
        </section>
      </section>
    </main>
  );
}
