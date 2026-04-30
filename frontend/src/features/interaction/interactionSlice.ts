import { createAsyncThunk, createSlice, type PayloadAction } from "@reduxjs/toolkit";
import { submitInteractionRequest } from "../../services/interactionApi";

export type InteractionMode = "form" | "chat";

export interface InteractionFormData {
  hcpName: string;
  date: string;
  notes: string;
  products: string;
  outcome: string;
}

interface InteractionState {
  mode: InteractionMode;
  form: InteractionFormData;
  chatInput: string;
  aiResponse: string;
  isSubmitting: boolean;
  error: string | null;
}

const initialState: InteractionState = {
  mode: "form",
  form: {
    hcpName: "",
    date: "",
    notes: "",
    products: "",
    outcome: ""
  },
  chatInput: "",
  aiResponse: "",
  isSubmitting: false,
  error: null
};

export const submitInteraction = createAsyncThunk(
  "interaction/submit",
  async (_: void, { getState, rejectWithValue }) => {
    try {
      const state = getState() as { interaction: InteractionState };
      return await submitInteractionRequest(state.interaction);
    } catch (error) {
      const message = error instanceof Error ? error.message : "Submission failed";
      return rejectWithValue(message);
    }
  }
);

const interactionSlice = createSlice({
  name: "interaction",
  initialState,
  reducers: {
    setMode(state, action: PayloadAction<InteractionMode>) {
      state.mode = action.payload;
      state.error = null;
    },
    updateFormField(
      state,
      action: PayloadAction<{ field: keyof InteractionFormData; value: string }>
    ) {
      state.form[action.payload.field] = action.payload.value;
    },
    setChatInput(state, action: PayloadAction<string>) {
      state.chatInput = action.payload;
    },
    clearAIResponse(state) {
      state.aiResponse = "";
      state.error = null;
    }
  },
  extraReducers: (builder) => {
    builder
      .addCase(submitInteraction.pending, (state) => {
        state.isSubmitting = true;
        state.error = null;
      })
      .addCase(submitInteraction.fulfilled, (state, action) => {
        state.isSubmitting = false;
        state.aiResponse = action.payload.ai_response || action.payload.message || "";
      })
      .addCase(submitInteraction.rejected, (state, action) => {
        state.isSubmitting = false;
        state.error = (action.payload as string) || "Submission failed";
      });
  }
});

export const { setMode, updateFormField, setChatInput, clearAIResponse } = interactionSlice.actions;
export default interactionSlice.reducer;
