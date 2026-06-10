import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import type { NativeStackScreenProps } from "@react-navigation/native-stack";
import { Heart, RefreshCw } from "lucide-react-native";
import { ActivityIndicator, Pressable, StyleSheet, View } from "react-native";

import { AppText } from "../../components/AppText";
import { Button } from "../../components/Button";
import { Screen } from "../../components/Screen";
import { StatusBanner } from "../../components/StatusBanner";
import type { MatchesStackParamList } from "../../navigation/types";
import { api } from "../../services/api/client";
import { colors, radius, spacing, touch } from "../../theme/tokens";
import type { MatchSuggestion } from "../../types/api";

type Props = NativeStackScreenProps<MatchesStackParamList, "MatchSuggestions">;

export function MatchSuggestionsScreen({ navigation }: Props) {
  const queryClient = useQueryClient();
  const suggestionsQuery = useQuery({
    queryKey: ["matches", "suggestions"],
    queryFn: () => api.get<{ results?: MatchSuggestion[] } | MatchSuggestion[]>("match/suggestions/")
  });
  const suggestions: MatchSuggestion[] = Array.isArray(suggestionsQuery.data) ? suggestionsQuery.data : suggestionsQuery.data?.results ?? [];
  const refreshMutation = useMutation({
    mutationFn: () => api.post<MatchSuggestion[]>("match/suggestions/refresh/"),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["matches", "suggestions"] })
  });

  return (
    <Screen scroll contentStyle={styles.stack}>
      <View style={styles.header}>
        <View>
          <AppText variant="title">Sugerencias</AppText>
          <AppText style={styles.copy}>Solo aparecen personas despues de completar la entrevista.</AppText>
        </View>
        <Pressable
          accessibilityRole="button"
          accessibilityLabel="Actualizar sugerencias"
          hitSlop={touch.hitSlop}
          onPress={() => refreshMutation.mutate()}
          style={styles.iconButton}
        >
          <RefreshCw color={colors.primary} size={22} />
        </Pressable>
      </View>
      {suggestionsQuery.isLoading ? <ActivityIndicator color={colors.primary} accessibilityLabel="Cargando sugerencias" /> : null}
      {suggestionsQuery.error ? <StatusBanner tone="error" message="No se pudieron cargar las sugerencias." /> : null}
      {!suggestionsQuery.isLoading && suggestions.length === 0 ? (
        <StatusBanner message="Aun no hay sugerencias. Completa tu perfil publico o intenta actualizar en unos minutos." />
      ) : null}
      {suggestions.map((suggestion) => (
        <Pressable
          key={suggestion.id}
          accessibilityRole="button"
          accessibilityLabel={`Ver compatibilidad con ${suggestion.candidate_profile?.display_name ?? "persona sugerida"}`}
          onPress={() => navigation.navigate("MatchDetail", { userId: suggestion.candidate, suggestionId: suggestion.id })}
          style={({ pressed }) => [styles.suggestion, pressed ? styles.pressed : null]}
        >
          <View style={styles.scoreBadge}>
            <Heart color={colors.onPrimary} size={18} fill={colors.onPrimary} />
            <AppText style={styles.score}>{Math.round(suggestion.score)}%</AppText>
          </View>
          <View style={styles.suggestionText}>
            <AppText variant="heading">{suggestion.candidate_profile?.display_name ?? "Perfil compatible"}</AppText>
            <AppText style={styles.copy}>
              {suggestion.candidate_profile?.city ? `${suggestion.candidate_profile.city}, ${suggestion.candidate_profile.country}` : "Afinidad estimada por valores y proyecto de vida"}
            </AppText>
          </View>
        </Pressable>
      ))}
      <Button accessibilityLabel="Actualizar sugerencias" variant="secondary" loading={refreshMutation.isPending} onPress={() => refreshMutation.mutate()}>
        Recalcular sugerencias
      </Button>
    </Screen>
  );
}

const styles = StyleSheet.create({
  stack: { gap: spacing.md },
  header: { flexDirection: "row", justifyContent: "space-between", gap: spacing.md, alignItems: "center" },
  copy: { color: colors.subdued },
  iconButton: { width: touch.min, height: touch.min, alignItems: "center", justifyContent: "center" },
  suggestion: {
    borderRadius: radius.md,
    backgroundColor: colors.surface,
    borderWidth: 1,
    borderColor: colors.border,
    padding: spacing.md,
    flexDirection: "row",
    alignItems: "center",
    gap: spacing.md
  },
  pressed: { opacity: 0.82 },
  scoreBadge: {
    minWidth: 72,
    minHeight: 72,
    borderRadius: radius.lg,
    backgroundColor: colors.primary,
    alignItems: "center",
    justifyContent: "center",
    gap: spacing.xxs
  },
  score: { color: colors.onPrimary, fontWeight: "800" },
  suggestionText: { flex: 1, gap: spacing.xs }
});
