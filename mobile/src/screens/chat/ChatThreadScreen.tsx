import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import type { NativeStackScreenProps } from "@react-navigation/native-stack";
import { Send } from "lucide-react-native";
import { useState } from "react";
import { FlatList, KeyboardAvoidingView, Platform, Pressable, StyleSheet, View } from "react-native";

import { ChatBubble } from "../../components/ChatBubble";
import { Screen } from "../../components/Screen";
import { StatusBanner } from "../../components/StatusBanner";
import { TextField } from "../../components/TextField";
import type { ChatsStackParamList } from "../../navigation/types";
import { api } from "../../services/api/client";
import { useSessionStore } from "../../stores/sessionStore";
import { colors, spacing, touch } from "../../theme/tokens";
import type { Message } from "../../types/api";

type Props = NativeStackScreenProps<ChatsStackParamList, "ChatThread">;

export function ChatThreadScreen({ route }: Props) {
  const user = useSessionStore((state) => state.user);
  const queryClient = useQueryClient();
  const [body, setBody] = useState("");
  const messagesQuery = useQuery({
    queryKey: ["chat", route.params.conversationId, "messages"],
    queryFn: () => api.get<Message[]>(`chat/conversations/${route.params.conversationId}/messages/`)
  });
  const sendMutation = useMutation({
    mutationFn: (text: string) =>
      api.post<Message>(`chat/conversations/${route.params.conversationId}/messages/`, {
        body: text,
        client_message_id: `${Date.now()}-${Math.random().toString(16).slice(2)}`
      }),
    onSuccess: () => {
      setBody("");
      queryClient.invalidateQueries({ queryKey: ["chat", route.params.conversationId, "messages"] });
      queryClient.invalidateQueries({ queryKey: ["chat", "conversations"] });
    }
  });
  const messages = messagesQuery.data ?? [];

  return (
    <KeyboardAvoidingView style={styles.flex} behavior={Platform.OS === "ios" ? "padding" : undefined}>
      <Screen contentStyle={styles.root}>
        {messagesQuery.error ? <StatusBanner tone="error" message="No se pudieron cargar los mensajes." /> : null}
        <FlatList
          data={messages}
          keyExtractor={(item) => item.id}
          renderItem={({ item }) => <ChatBubble text={item.body} mine={item.sender === user?.id} status={item.status} />}
          contentContainerStyle={styles.list}
        />
        <View style={styles.composer}>
          <View style={styles.inputWrap}>
            <TextField label="Mensaje" value={body} onChangeText={setBody} multiline style={styles.input} />
          </View>
          <Pressable
            accessibilityRole="button"
            accessibilityLabel="Enviar mensaje"
            disabled={!body.trim() || sendMutation.isPending}
            hitSlop={touch.hitSlop}
            onPress={() => sendMutation.mutate(body.trim())}
            style={({ pressed }) => [styles.send, pressed ? styles.pressed : null, !body.trim() ? styles.disabled : null]}
          >
            <Send color={colors.onPrimary} size={22} />
          </Pressable>
        </View>
      </Screen>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  flex: { flex: 1 },
  root: { gap: spacing.sm },
  list: { paddingVertical: spacing.sm },
  composer: { flexDirection: "row", alignItems: "flex-end", gap: spacing.sm },
  inputWrap: { flex: 1 },
  input: { minHeight: 56, maxHeight: 120 },
  send: {
    width: touch.min,
    height: touch.min,
    borderRadius: touch.min / 2,
    backgroundColor: colors.primary,
    alignItems: "center",
    justifyContent: "center",
    marginBottom: spacing.xs
  },
  pressed: { opacity: 0.82 },
  disabled: { opacity: 0.45 }
});
