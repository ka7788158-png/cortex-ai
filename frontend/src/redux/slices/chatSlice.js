import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";
import api from "../../config/axios";

// 1. Fetch sidebar conversations
export const fetchConversations = createAsyncThunk(
  "chat/fetchConversations",
  async (_, { rejectWithValue }) => {
    try {
      const res = await api.get("/chat/conversations");
      return res.data.conversations;
    } catch (err) {
      return rejectWithValue(err.response?.data?.detail || "Failed to load chats");
    }
  }
);

// 2. Load messages for a selected conversation
export const fetchMessages = createAsyncThunk(
  "chat/fetchMessages",
  async (conversationId, { rejectWithValue }) => {
    try {
      const res = await api.get(`/chat/conversations/${conversationId}/messages`);
      return {
        conversationId,
        messages: res.data.messages,
      };
    } catch (err) {
      return rejectWithValue(err.response?.data?.detail || "Failed to load messages");
    }
  }
);

// 3. Send prompt to Multi-Agent Orchestrator (:8003)
export const sendAgentPrompt = createAsyncThunk(
  "chat/sendAgentPrompt",
  async ({ prompt, conversationId, mode }, { dispatch, rejectWithValue }) => {
    try {
      const res = await api.post("/agent/run", {
        prompt,
        conversation_id: conversationId || null,
        mode,
      });
      // Refresh sidebar list so auto-generated titles & order update immediately
      dispatch(fetchConversations());
      return res.data;
    } catch (err) {
      return rejectWithValue(err.response?.data?.detail || "Agent request failed");
    }
  }
);

// 4. Delete a conversation
export const deleteConversation = createAsyncThunk(
  "chat/deleteConversation",
  async (conversationId, { rejectWithValue }) => {
    try {
      await api.delete(`/chat/conversations/${conversationId}`);
      return conversationId;
    } catch (err) {
      return rejectWithValue(err.response?.data?.detail || "Failed to delete chat");
    }
  }
);

const chatSlice = createSlice({
  name: "chat",
  initialState: {
    conversations: [],
    activeConversationId: null,
    messages: [],
    mode: "auto",
    loadingConversations: false,
    loadingMessages: false,
    sending: false,
    error: null,
  },
  reducers: {
    startNewChat: (state) => {
      state.activeConversationId = null;
      state.messages = [];
      state.error = null;
    },
    setAgentMode: (state, action) => {
      state.mode = action.payload;
    },
    addOptimisticUserMessage: (state, action) => {
      state.messages.push({
        id: `temp-${Date.now()}`,
        role: "user",
        content: action.payload,
      });
    },
  },
  extraReducers: (builder) => {
    builder
      // Fetch conversations
      .addCase(fetchConversations.pending, (state) => {
        state.loadingConversations = true;
      })
      .addCase(fetchConversations.fulfilled, (state, action) => {
        state.loadingConversations = false;
        state.conversations = action.payload;
      })
      .addCase(fetchConversations.rejected, (state, action) => {
        state.loadingConversations = false;
        state.error = action.payload;
      })

      // Fetch messages
      .addCase(fetchMessages.pending, (state) => {
        state.loadingMessages = true;
        state.error = null;
      })
      .addCase(fetchMessages.fulfilled, (state, action) => {
        state.loadingMessages = false;
        state.activeConversationId = action.payload.conversationId;
        state.messages = action.payload.messages;
      })
      .addCase(fetchMessages.rejected, (state, action) => {
        state.loadingMessages = false;
        state.error = action.payload;
      })

      // Send prompt to Agent
      .addCase(sendAgentPrompt.pending, (state) => {
        state.sending = true;
        state.error = null;
      })
      .addCase(sendAgentPrompt.fulfilled, (state, action) => {
        state.sending = false;
        state.activeConversationId = action.payload.conversation_id;
        // Replace optimistic message with persisted user + assistant messages
        state.messages = [
          ...state.messages.filter((m) => !String(m.id).startsWith("temp-")),
          action.payload.user_message,
          action.payload.assistant_message,
        ];
      })
      .addCase(sendAgentPrompt.rejected, (state, action) => {
        state.sending = false;
        state.error = action.payload;
      })

      // Delete conversation
      .addCase(deleteConversation.fulfilled, (state, action) => {
        state.conversations = state.conversations.filter((c) => c.id !== action.payload);
        if (state.activeConversationId === action.payload) {
          state.activeConversationId = null;
          state.messages = [];
        }
      });
  },
});

export const { startNewChat, setAgentMode, addOptimisticUserMessage } = chatSlice.actions;
export default chatSlice.reducer;
