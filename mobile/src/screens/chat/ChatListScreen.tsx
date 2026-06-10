import { useQuery } from "@tanstack/react-query";
import type { NativeStackScreenProps } from "@react-navigation/native-stack";
import { MessageCircle } from "lucide-react-native";
import { ActivityIndicator, Pressable, StyleSheet, View } from "react-native";

import { AppText } from "../../components/AppText";
import { Screen } from "../../components/Screen";
import { StatusBanner } from "../../components/StatusBanner";
import type { ChatsStackParamList } from "../../navigation/types";
import { api } from "../../services/api/client";
import { colors, radius, spacing } from "../../theme/tokens";
import type { Conversation } from "../../types/api";

type Props = NativeStackScreenProps<ChatsStackParamList, "ChatList">;

export function ChatListScreen({ navigation }: Props) {
  const conversationsQuery = useQuery({
    queryKey: ["chat", "conversations"],
    queryFn: () => api.get<Conversation[]>("chat/conversations/")
  });
  const conversations: Conversation[] = conversationsQuery.data ?? [];

  return (
    <Screen scroll contentStyle={styles.stack}>
      {conversationsQuery.isLoading ? <ActivityIndicator color={colors.primary} accessibilityLabel="Cargando conversaciones" /> : null}
      {conversationsQuery.error ? <StatusBanner tone="error" message="No se pudieron cargar los chats." /> : null}
      {!conversationsQuery.isLoading && conversations.length === 0 ? <StatusBanner message="Cuando inicies una conversacion desde una sugerencia, aparecera aqui." /> : null}
      {conversations.map((conversation) => (
        <Pressable
          key={conversation.id}
          accessibilityRole="button"
          accessibilityLabel="Abrir conversacion"
          onPress={() => navigation.navigate("ChatThread", { conversationId: conversation.id })}
          style={({ pressed }) => [styles.row, pressed ? styles.pressed : null]}
        >
          <View style={styles.icon}>
            <MessageCircle color={colors.primary} size={22} />
          </View>
          <View style={styles.body}>
            <AppText style={styles.name}>Conversacion</AppText>
            <AppText variant="small" style={styles.preview} numberOfLines={2}>
              {conversation.last_message?.body ?? "Sin mensajes todavia"}
            </AppText>
          </View>
        </Pressable>
      ))}
    </Screen>
  );
}

const styles = StyleSheet.create({
  stack: { gap: spacing.sm },
  row: {
    flexDirection: "row",
    gap: spacing.md,
    alignItems: "center",
    padding: spacing.md,
    borderRadius: radius.md,
    backgroundColor: colors.surface,
    borderWidth: 1,
    borderColor: colors.border
  },
  pressed: { opacity: 0.82 },
  icon: { width: 48, height: 48, borderRadius: 24, backgroundColor: colors.muted, alignItems: "center", justifyContent: "center" },
  body: { flex: 1 },
  name: { fontWeight: "700" },
  preview: { color: colors.subtle }
});
