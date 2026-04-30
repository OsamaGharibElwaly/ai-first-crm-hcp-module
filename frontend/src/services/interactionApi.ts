interface InteractionPayload {
  mode: "form" | "chat";
  form: {
    hcpName: string;
    date: string;
    notes: string;
    products: string;
    outcome: string;
  };
  chatInput: string;
}

interface InteractionResponse {
  success: boolean;
  message: string;
  ai_response?: string;
  interaction_id?: string;
}

export async function submitInteractionRequest(payload: InteractionPayload): Promise<InteractionResponse> {
  const apiBaseUrl = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";
  const endpoint = payload.mode === "form" ? "/log-interaction" : "/chat-interaction";
  const body =
    payload.mode === "form"
      ? {
          hcpId: payload.form.hcpName || "demo-hcp",
          hcpName: payload.form.hcpName,
          date: payload.form.date,
          notes: payload.form.notes,
          products: payload.form.products
            .split(",")
            .map((item) => item.trim())
            .filter(Boolean),
          outcome: payload.form.outcome
        }
      : {
          hcpId: payload.form.hcpName || "demo-hcp",
          message: payload.chatInput,
          context: `HCP=${payload.form.hcpName || "N/A"}`
        };

  const res = await fetch(`${apiBaseUrl}${endpoint}`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify(body)
  });

  if (!res.ok) {
    let errorMessage = "Failed to submit interaction";
    try {
      const errorJson = (await res.json()) as { detail?: string };
      if (errorJson?.detail) {
        errorMessage = errorJson.detail;
      }
    } catch {
      // Keep fallback message when response body is not JSON.
    }
    throw new Error(errorMessage);
  }

  return (await res.json()) as InteractionResponse;
}
