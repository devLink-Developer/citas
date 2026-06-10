export type RootStackParamList = {
  Auth: undefined;
  Onboarding: undefined;
  App: undefined;
};

export type AuthStackParamList = {
  Welcome: undefined;
  Login: undefined;
  Register: undefined;
};

export type OnboardingStackParamList = {
  OnboardingChat: undefined;
  ProfileGenerating: undefined;
};

export type AppTabParamList = {
  MatchesTab: undefined;
  ChatsTab: undefined;
  ProfileTab: undefined;
  SettingsTab: undefined;
};

export type MatchesStackParamList = {
  MatchSuggestions: undefined;
  MatchDetail: { userId: string; suggestionId?: string };
};

export type ChatsStackParamList = {
  ChatList: undefined;
  ChatThread: { conversationId: string };
};

export type ProfileStackParamList = {
  MyProfile: undefined;
  PsychologyProfile: undefined;
};

export type SettingsStackParamList = {
  Settings: undefined;
  Privacy: undefined;
};
