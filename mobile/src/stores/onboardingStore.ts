import { create } from "zustand";

type DraftState = {
  drafts: Record<string, string>;
  setDraft: (questionCode: string, answer: string) => void;
  clear: () => void;
};

export const useOnboardingStore = create<DraftState>((set) => ({
  drafts: {},
  setDraft: (questionCode, answer) => set((state) => ({ drafts: { ...state.drafts, [questionCode]: answer } })),
  clear: () => set({ drafts: {} })
}));
