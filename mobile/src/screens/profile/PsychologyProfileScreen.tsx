import { useQuery } from "@tanstack/react-query";
import { ActivityIndicator, StyleSheet, View } from "react-native";

import { AppText } from "../../components/AppText";
import { Screen } from "../../components/Screen";
import { StatusBanner } from "../../components/StatusBanner";
import { api } from "../../services/api/client";
import { colors, radius, spacing } from "../../theme/tokens";
import type { PsychProfile } from "../../types/api";

const labels: Record<string, string> = {
  values: "Valores",
  future: "Proyecto de vida",
  attachment: "Apego emocional",
  communication: "Comunicacion",
  conflict: "Conflictos",
  lifestyle: "Estilo de vida"
};

export function PsychologyProfileScreen() {
  const profileQuery = useQuery({ queryKey: ["psych-profile"], queryFn: () => api.get<PsychProfile>("profile/psychological/") });
  const profile = profileQuery.data;

  return (
    <Screen scroll contentStyle={styles.stack}>
      <View>
        <AppText variant="title">Afinidad</AppText>
        <AppText style={styles.copy}>Resumen orientativo. No es evaluacion clinica.</AppText>
      </View>
      {profileQuery.isLoading ? <ActivityIndicator color={colors.primary} accessibilityLabel="Cargando perfil psicologico" /> : null}
      {profileQuery.error ? <StatusBanner tone="error" message="Todavia no hay perfil psicologico activo." /> : null}
      {profile ? (
        <>
          <StatusBanner message={profile.summary_es} />
          {(Object.entries(profile.category_scores_json) as [string, { score: number; confidence: number }][]).map(([key, value]) => (
            <View key={key} style={styles.metric}>
              <View style={styles.metricHeader}>
                <AppText style={styles.metricLabel}>{labels[key] ?? key}</AppText>
                <AppText style={styles.metricValue}>{value.score}%</AppText>
              </View>
              <View style={styles.track}>
                <View style={[styles.fill, { width: `${value.score}%` }]} />
              </View>
            </View>
          ))}
          <View style={styles.notes}>
            {profile.matching_notes_es.map((note: string) => (
              <AppText key={note} style={styles.copy}>
                {note}
              </AppText>
            ))}
          </View>
        </>
      ) : null}
    </Screen>
  );
}

const styles = StyleSheet.create({
  stack: { gap: spacing.md },
  copy: { color: colors.subdued },
  metric: { gap: spacing.xs },
  metricHeader: { flexDirection: "row", justifyContent: "space-between" },
  metricLabel: { fontWeight: "700" },
  metricValue: { color: colors.primary, fontWeight: "800" },
  track: { height: 8, borderRadius: 999, backgroundColor: colors.muted, overflow: "hidden" },
  fill: { height: 8, borderRadius: 999, backgroundColor: colors.accent },
  notes: { backgroundColor: colors.surface, borderRadius: radius.md, padding: spacing.md, gap: spacing.xs }
});
