import type { NativeStackScreenProps } from "@react-navigation/native-stack";
import { useState } from "react";
import { StyleSheet, View } from "react-native";

import { AppText } from "../../components/AppText";
import { Button } from "../../components/Button";
import { Screen } from "../../components/Screen";
import { StatusBanner } from "../../components/StatusBanner";
import { TextField } from "../../components/TextField";
import type { AuthStackParamList } from "../../navigation/types";
import { useSessionStore } from "../../stores/sessionStore";
import { colors, spacing } from "../../theme/tokens";

type Props = NativeStackScreenProps<AuthStackParamList, "Register">;

export function RegisterScreen({ navigation }: Props) {
  const register = useSessionStore((state) => state.register);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function submit() {
    setLoading(true);
    setError(null);
    try {
      await register(email.trim(), password);
    } catch (exc) {
      setError(exc instanceof Error ? exc.message : "No se pudo crear la cuenta.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <Screen scroll>
      <View style={styles.stack}>
        <AppText variant="title">Crear cuenta</AppText>
        <AppText style={styles.copy}>Al continuar aceptas usar IA para generar un perfil de afinidad orientativo.</AppText>
        <TextField label="Email" autoCapitalize="none" keyboardType="email-address" value={email} onChangeText={setEmail} />
        <TextField label="Contrasena" secureTextEntry value={password} onChangeText={setPassword} />
        {error ? <StatusBanner tone="error" message={error} /> : null}
        <Button accessibilityLabel="Crear cuenta" loading={loading} disabled={!email || password.length < 8} onPress={submit}>
          Crear cuenta
        </Button>
        <Button accessibilityLabel="Ya tengo cuenta" variant="ghost" onPress={() => navigation.navigate("Login")}>
          Ya tengo cuenta
        </Button>
      </View>
    </Screen>
  );
}

const styles = StyleSheet.create({
  stack: { gap: spacing.md },
  copy: { color: colors.subdued }
});
