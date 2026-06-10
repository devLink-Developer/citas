import { StyleSheet, View } from "react-native";

import { AppText } from "../../components/AppText";
import { Screen } from "../../components/Screen";
import { StatusBanner } from "../../components/StatusBanner";
import { colors, spacing } from "../../theme/tokens";

export function PrivacyScreen() {
  return (
    <Screen scroll contentStyle={styles.stack}>
      <View>
        <AppText variant="title">Privacidad</AppText>
        <AppText style={styles.copy}>Controles base del MVP productivo.</AppText>
      </View>
      <StatusBanner message="Tus respuestas se usan para generar un perfil derivado. El matching usa el perfil, no expone tus respuestas crudas a otras personas." />
      <AppText style={styles.copy}>El backend esta preparado para borrar, ocultar o exportar el perfil derivado. Las respuestas crudas deben purgarse o anonimizarse tras 30 dias.</AppText>
      <AppText style={styles.copy}>La app bloquea menores y contenido sensible antes de generar compatibilidad.</AppText>
    </Screen>
  );
}

const styles = StyleSheet.create({
  stack: { gap: spacing.md },
  copy: { color: colors.subdued }
});
