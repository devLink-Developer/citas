import { useMutation, useQuery } from "@tanstack/react-query";
import type { NativeStackScreenProps } from "@react-navigation/native-stack";
import { MessageCircle } from "lucide-react-native";
import { ActivityIndicator, StyleSheet, View } from "react-native";

import { AppText } from "../../components/AppText";
import { Button } from "../../components/Button";
import { Screen } from "../../components/Screen";
import { StatusBanner } from "../../components/StatusBanner";
import type { MatchesStackParamList } from "../../navigation/types";
import { api } from "../../services/api/client";
import { colors, radius, spacing } from "../../theme/tokens";
import type { Conversation } from "../../types/api";

type Props = NativeStackScreenProps<MatchesStackParamList, "MatchDetail">;

type Compatibility = {
  categories: Record<string, number>;
  final_score: number;
  financial_style: number;
};

const labels: Record<string, string> = {
  values: "Valores",
  future: "Proyecto de vida",
  attachment: "Apego emocional",
  communication: "Comunicacion",
  conflict: "Conflictos",
  lifestyle: "Estilo de vida"
};

export function MatchDetailScreen({ route }: Props) {
  const compatibilityQuery = useQuery({
    queryKey: ["match", "compatibility", route.params.userId],
    queryFn: () => api.get<Compatibility>(`match/${route.params.userId}/compatibility/`)
  });
  const startChatMutation = useMutation({
    mutationFn: () => api.post<Conversation>("chat/conversations/", { target_user_id: route.params.userId })
  });

  return (
    <Screen scroll contentStyle={styles.stack}>
      {compatibilityQuery.isLoading ? <ActivityIndicator color={colors.primary} accessibilityLabel="Cargando compatibilidad" /> : null}
      {compatibilityQuery.error ? <StatusBanner tone="error" message="No se pudo cargar el detalle." /> : null}
      {compatibilityQuery.data ? (
        <>
          <View style={styles.hero}>
            <AppText variant="title">{Math.round(compatibilityQuery.data.final_score)}%</AppText>
            <AppText style={styles.copy}>Afinidad estimada. El score es deterministico y no clinico.</AppText>
          </View>
          {(Object.entries(compatibilityQuery.data.categories) as [string, number][]).map(([key, value]) => (
            <View key={key} style={styles.metric}>
              <View style={styles.metricHeader}>
                <AppText style={styles.metricLabel}>{labels[key] ?? key}</AppText>
                <AppText style={styles.metricValue}>{Math.round(value)}%</AppText>
              </View>
              <View style={styles.track}>
                <View style={[styles.fill, { width: `${Math.max(0, Math.min(100, value))}%` }]} />
              </View>
            </View>
          ))}
          <Button accessibilityLabel="Crear conversacion" loading={startChatMutation.isPending} onPress={() => startChatMutation.mutate()}>
            <MessageCircle color={colors.onPrimary} size={18} /> Iniciar chat
          </Button>
          {startChatMutation.data ? <StatusBanner tone="success" message="Conversacion creada. Abrela desde la pestana Chats." /> : null}
        </>
      ) : null}
    </Screen>
  );
}

const styles = StyleSheet.create({
  stack: { gap: spacing.md },
  hero: { backgroundColor: colors.primary, borderRadius: radius.md, padding: spacing.lg, gap: spacing.xs },
  copy: { color: colors.subdued },
  metric: { gap: spacing.xs },
  metricHeader: { flexDirection: "row", justifyContent: "space-between" },
  metricLabel: { fontWeight: "700" },
  metricValue: { color: colors.primary, fontWeight: "800" },
  track: { height: 8, borderRadius: 999, backgroundColor: colors.muted, overflow: "hidden" },
  fill: { height: 8, borderRadius: 999, backgroundColor: colors.accent }
});
