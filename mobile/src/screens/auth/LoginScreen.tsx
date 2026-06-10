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

type Props = NativeStackScreenProps<AuthStackParamList, "Login">;

export function LoginScreen({ navigation }: Props) {
  const login = useSessionStore((state) => state.login);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function submit() {
    setLoading(true);
    setError(null);
    try {
      await login(email.trim(), password);
    } catch (exc) {
      setError(exc instanceof Error ? exc.message : "No se pudo iniciar sesion.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <Screen scroll>
      <View style={styles.stack}>
        <AppText variant="title">Iniciar sesion</AppText>
        <TextField label="Email" autoCapitalize="none" keyboardType="email-address" value={email} onChangeText={setEmail} />
        <TextField label="Contrasena" secureTextEntry value={password} onChangeText={setPassword} />
        {error ? <StatusBanner tone="error" message={error} /> : null}
        <Button accessibilityLabel="Entrar" loading={loading} disabled={!email || !password} onPress={submit}>
          Entrar
        </Button>
        <Button accessibilityLabel="Crear cuenta" variant="ghost" onPress={() => navigation.navigate("Register")}>
          Crear cuenta
        </Button>
      </View>
    </Screen>
  );
}

const styles = StyleSheet.create({
  stack: { gap: spacing.md },
  hint: { color: colors.subtle }
});
