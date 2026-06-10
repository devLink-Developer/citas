import type { NativeStackScreenProps } from "@react-navigation/native-stack";
import { ShieldCheck } from "lucide-react-native";
import { StyleSheet, View } from "react-native";

import { AppText } from "../../components/AppText";
import { Button } from "../../components/Button";
import { Screen } from "../../components/Screen";
import { colors, spacing } from "../../theme/tokens";
import type { AuthStackParamList } from "../../navigation/types";

type Props = NativeStackScreenProps<AuthStackParamList, "Welcome">;

export function WelcomeScreen({ navigation }: Props) {
  return (
    <Screen contentStyle={styles.content}>
      <View style={styles.brand}>
        <ShieldCheck color={colors.primary} size={44} />
        <AppText variant="title">Citas</AppText>
      </View>
      <View style={styles.copy}>
        <AppText variant="heading">Compatibilidad antes que escaparates.</AppText>
        <AppText style={styles.body}>
          Responde una entrevista conversacional y recibe sugerencias basadas en valores, proyecto de vida y comunicacion.
        </AppText>
      </View>
      <View style={styles.actions}>
        <Button accessibilityLabel="Crear cuenta" onPress={() => navigation.navigate("Register")}>
          Crear cuenta
        </Button>
        <Button accessibilityLabel="Iniciar sesion" variant="secondary" onPress={() => navigation.navigate("Login")}>
          Iniciar sesion
        </Button>
      </View>
      <AppText variant="caption" style={styles.privacy}>
        Solo para mayores de 18. El perfil es orientativo y no clinico.
      </AppText>
    </Screen>
  );
}

const styles = StyleSheet.create({
  content: { justifyContent: "space-between", paddingVertical: spacing.xl },
  brand: { gap: spacing.sm },
  copy: { gap: spacing.md },
  body: { color: colors.subdued },
  actions: { gap: spacing.sm },
  privacy: { color: colors.subtle }
});
