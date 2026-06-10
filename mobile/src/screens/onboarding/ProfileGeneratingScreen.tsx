import { useQuery } from "@tanstack/react-query";
import type { NativeStackScreenProps } from "@react-navigation/native-stack";
import { ActivityIndicator, StyleSheet, View } from "react-native";

import { AppText } from "../../components/AppText";
import { Button } from "../../components/Button";
import { Screen } from "../../components/Screen";
import { StatusBanner } from "../../components/StatusBanner";
import type { OnboardingStackParamList } from "../../navigation/types";
import { api } from "../../services/api/client";
import { useSessionStore } from "../../stores/sessionStore";
import { colors, spacing } from "../../theme/tokens";
import type { AnalysisJob, User } from "../../types/api";

type Props = NativeStackScreenProps<OnboardingStackParamList, "ProfileGenerating">;

export function ProfileGeneratingScreen({ navigation }: Props) {
  const setAuthUser = useSessionStore((state) => state.user);
  const hydrate = useSessionStore((state) => state.hydrate);
  const jobQuery = useQuery({
    queryKey: ["analysis", "latest"],
    queryFn: () => api.get<AnalysisJob>("analysis/jobs/latest/"),
    refetchInterval: (query) => (query.state.data?.status === "completed" || query.state.data?.status === "failed" || query.state.data?.status === "blocked" ? false : 2500)
  });

  async function refreshMe() {
    await api.get<User>("auth/me/");
    await hydrate();
  }

  const status = jobQuery.data?.status;
  const done = status === "completed";
  const failed = status === "failed" || status === "failed_validation" || status === "blocked";

  return (
    <Screen contentStyle={styles.content}>
      <View style={styles.main}>
        {done ? null : <ActivityIndicator size="large" color={colors.primary} accessibilityLabel="Generando perfil" />}
        <AppText variant="title">{done ? "Perfil listo" : "Generando tu perfil"}</AppText>
        <AppText style={styles.copy}>
          {done
            ? "Tu entrevista ya fue procesada. Ahora puedes ver sugerencias con desglose de afinidad."
            : "Estamos revisando tus respuestas con reglas de seguridad y calculo deterministico."}
        </AppText>
        {failed ? <StatusBanner tone="error" message={jobQuery.data?.error || "El analisis no pudo completarse."} /> : null}
        {done ? (
          <Button accessibilityLabel="Entrar a la app" onPress={refreshMe}>
            Entrar a la app
          </Button>
        ) : (
          <Button accessibilityLabel="Actualizar estado" variant="secondary" onPress={() => jobQuery.refetch()}>
            Actualizar
          </Button>
        )}
        {setAuthUser ? null : <Button accessibilityLabel="Volver a entrevista" variant="ghost" onPress={() => navigation.replace("OnboardingChat")}>Volver</Button>}
      </View>
    </Screen>
  );
}

const styles = StyleSheet.create({
  content: { justifyContent: "center" },
  main: { gap: spacing.md, alignItems: "stretch" },
  copy: { color: colors.subdued }
});
