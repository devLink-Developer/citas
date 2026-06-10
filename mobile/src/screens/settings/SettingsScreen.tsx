import type { NativeStackScreenProps } from "@react-navigation/native-stack";
import { LogOut, Shield } from "lucide-react-native";
import { StyleSheet, View } from "react-native";

import { AppText } from "../../components/AppText";
import { Button } from "../../components/Button";
import { Screen } from "../../components/Screen";
import type { SettingsStackParamList } from "../../navigation/types";
import { useSessionStore } from "../../stores/sessionStore";
import { colors, spacing } from "../../theme/tokens";

type Props = NativeStackScreenProps<SettingsStackParamList, "Settings">;

export function SettingsScreen({ navigation }: Props) {
  const user = useSessionStore((state) => state.user);
  const logout = useSessionStore((state) => state.logout);
  return (
    <Screen contentStyle={styles.stack}>
      <View>
        <AppText variant="title">Ajustes</AppText>
        <AppText style={styles.copy}>{user?.email}</AppText>
      </View>
      <Button accessibilityLabel="Ver privacidad" variant="secondary" onPress={() => navigation.navigate("Privacy")}>
        <Shield color={colors.foreground} size={18} /> Privacidad
      </Button>
      <Button accessibilityLabel="Cerrar sesion" variant="danger" onPress={logout}>
        <LogOut color={colors.onPrimary} size={18} /> Cerrar sesion
      </Button>
    </Screen>
  );
}

const styles = StyleSheet.create({
  stack: { gap: spacing.md },
  copy: { color: colors.subdued }
});
