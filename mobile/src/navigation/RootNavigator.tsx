import { createBottomTabNavigator } from "@react-navigation/bottom-tabs";
import { createNativeStackNavigator } from "@react-navigation/native-stack";
import { Heart, MessageCircle, Settings, User } from "lucide-react-native";

import { LoginScreen } from "../screens/auth/LoginScreen";
import { RegisterScreen } from "../screens/auth/RegisterScreen";
import { WelcomeScreen } from "../screens/auth/WelcomeScreen";
import { ChatListScreen } from "../screens/chat/ChatListScreen";
import { ChatThreadScreen } from "../screens/chat/ChatThreadScreen";
import { MatchDetailScreen } from "../screens/matches/MatchDetailScreen";
import { MatchSuggestionsScreen } from "../screens/matches/MatchSuggestionsScreen";
import { OnboardingChatScreen } from "../screens/onboarding/OnboardingChatScreen";
import { ProfileGeneratingScreen } from "../screens/onboarding/ProfileGeneratingScreen";
import { MyProfileScreen } from "../screens/profile/MyProfileScreen";
import { PsychologyProfileScreen } from "../screens/profile/PsychologyProfileScreen";
import { PrivacyScreen } from "../screens/settings/PrivacyScreen";
import { SettingsScreen } from "../screens/settings/SettingsScreen";
import { useSessionStore } from "../stores/sessionStore";
import { colors, touch } from "../theme/tokens";
import type {
  AppTabParamList,
  AuthStackParamList,
  ChatsStackParamList,
  MatchesStackParamList,
  OnboardingStackParamList,
  ProfileStackParamList,
  SettingsStackParamList
} from "./types";

const AuthStack = createNativeStackNavigator<AuthStackParamList>();
const OnboardingStack = createNativeStackNavigator<OnboardingStackParamList>();
const Tabs = createBottomTabNavigator<AppTabParamList>();
const MatchesStack = createNativeStackNavigator<MatchesStackParamList>();
const ChatsStack = createNativeStackNavigator<ChatsStackParamList>();
const ProfileStack = createNativeStackNavigator<ProfileStackParamList>();
const SettingsStack = createNativeStackNavigator<SettingsStackParamList>();

function screenOptions() {
  return {
    headerStyle: { backgroundColor: colors.background },
    headerTitleStyle: { color: colors.foreground },
    headerShadowVisible: false,
    contentStyle: { backgroundColor: colors.background }
  };
}

function AuthNavigator() {
  return (
    <AuthStack.Navigator screenOptions={{ headerShown: false }}>
      <AuthStack.Screen name="Welcome" component={WelcomeScreen} />
      <AuthStack.Screen name="Login" component={LoginScreen} />
      <AuthStack.Screen name="Register" component={RegisterScreen} />
    </AuthStack.Navigator>
  );
}

function OnboardingNavigator() {
  return (
    <OnboardingStack.Navigator screenOptions={screenOptions}>
      <OnboardingStack.Screen name="OnboardingChat" component={OnboardingChatScreen} options={{ title: "Entrevista" }} />
      <OnboardingStack.Screen name="ProfileGenerating" component={ProfileGeneratingScreen} options={{ title: "Perfil" }} />
    </OnboardingStack.Navigator>
  );
}

function MatchesNavigator() {
  return (
    <MatchesStack.Navigator screenOptions={screenOptions}>
      <MatchesStack.Screen name="MatchSuggestions" component={MatchSuggestionsScreen} options={{ title: "Sugerencias" }} />
      <MatchesStack.Screen name="MatchDetail" component={MatchDetailScreen} options={{ title: "Compatibilidad" }} />
    </MatchesStack.Navigator>
  );
}

function ChatsNavigator() {
  return (
    <ChatsStack.Navigator screenOptions={screenOptions}>
      <ChatsStack.Screen name="ChatList" component={ChatListScreen} options={{ title: "Chats" }} />
      <ChatsStack.Screen name="ChatThread" component={ChatThreadScreen} options={{ title: "Conversacion" }} />
    </ChatsStack.Navigator>
  );
}

function ProfileNavigator() {
  return (
    <ProfileStack.Navigator screenOptions={screenOptions}>
      <ProfileStack.Screen name="MyProfile" component={MyProfileScreen} options={{ title: "Perfil" }} />
      <ProfileStack.Screen name="PsychologyProfile" component={PsychologyProfileScreen} options={{ title: "Afinidad" }} />
    </ProfileStack.Navigator>
  );
}

function SettingsNavigator() {
  return (
    <SettingsStack.Navigator screenOptions={screenOptions}>
      <SettingsStack.Screen name="Settings" component={SettingsScreen} options={{ title: "Ajustes" }} />
      <SettingsStack.Screen name="Privacy" component={PrivacyScreen} options={{ title: "Privacidad" }} />
    </SettingsStack.Navigator>
  );
}

function AppTabs() {
  return (
    <Tabs.Navigator
      screenOptions={{
        headerShown: false,
        tabBarActiveTintColor: colors.primary,
        tabBarInactiveTintColor: colors.subtle,
        tabBarStyle: { minHeight: 64, paddingTop: 6, paddingBottom: 8 },
        tabBarItemStyle: { minHeight: touch.min }
      }}
    >
      <Tabs.Screen name="MatchesTab" component={MatchesNavigator} options={{ title: "Matches", tabBarIcon: ({ color }) => <Heart color={color} size={22} /> }} />
      <Tabs.Screen name="ChatsTab" component={ChatsNavigator} options={{ title: "Chats", tabBarIcon: ({ color }) => <MessageCircle color={color} size={22} /> }} />
      <Tabs.Screen name="ProfileTab" component={ProfileNavigator} options={{ title: "Perfil", tabBarIcon: ({ color }) => <User color={color} size={22} /> }} />
      <Tabs.Screen name="SettingsTab" component={SettingsNavigator} options={{ title: "Ajustes", tabBarIcon: ({ color }) => <Settings color={color} size={22} /> }} />
    </Tabs.Navigator>
  );
}

export function RootNavigator() {
  const user = useSessionStore((state) => state.user);
  if (!user) {
    return <AuthNavigator />;
  }
  if (!user.has_completed_onboarding) {
    return <OnboardingNavigator />;
  }
  return <AppTabs />;
}
