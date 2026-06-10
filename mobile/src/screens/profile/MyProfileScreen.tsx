import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import type { NativeStackScreenProps } from "@react-navigation/native-stack";
import { StyleSheet, View } from "react-native";

import { AppText } from "../../components/AppText";
import { Button } from "../../components/Button";
import { Screen } from "../../components/Screen";
import { StatusBanner } from "../../components/StatusBanner";
import { TextField } from "../../components/TextField";
import type { ProfileStackParamList } from "../../navigation/types";
import { api } from "../../services/api/client";
import { colors, spacing } from "../../theme/tokens";
import type { DatingProfile } from "../../types/api";

type Props = NativeStackScreenProps<ProfileStackParamList, "MyProfile">;

export function MyProfileScreen({ navigation }: Props) {
  const queryClient = useQueryClient();
  const profileQuery = useQuery({ queryKey: ["profile"], queryFn: () => api.get<DatingProfile>("profile/") });
  const profile = profileQuery.data;
  const saveMutation = useMutation({
    mutationFn: (payload: Partial<DatingProfile>) => api.patch<DatingProfile>("profile/", payload),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["profile"] })
  });

  return (
    <Screen scroll contentStyle={styles.stack}>
      <View>
        <AppText variant="title">Mi perfil</AppText>
        <AppText style={styles.copy}>Tu perfil publico controla si puedes aparecer en sugerencias.</AppText>
      </View>
      {profileQuery.error ? <StatusBanner tone="error" message="No se pudo cargar el perfil." /> : null}
      {profile ? (
        <>
          <TextField label="Nombre visible" value={profile.display_name} onChangeText={(display_name) => queryClient.setQueryData(["profile"], { ...profile, display_name })} />
          <TextField label="Ciudad" value={profile.city} onChangeText={(city) => queryClient.setQueryData(["profile"], { ...profile, city })} />
          <TextField
            label="Bio"
            multiline
            value={profile.bio}
            onChangeText={(bio) => queryClient.setQueryData(["profile"], { ...profile, bio })}
            style={styles.bio}
          />
          <Button
            accessibilityLabel="Guardar perfil"
            loading={saveMutation.isPending}
            onPress={() =>
              saveMutation.mutate({
                display_name: profile.display_name,
                city: profile.city,
                bio: profile.bio,
                visibility_status: profile.visibility_status === "visible" ? "visible" : "draft"
              })
            }
          >
            Guardar
          </Button>
          <Button accessibilityLabel="Ver perfil psicologico" variant="secondary" onPress={() => navigation.navigate("PsychologyProfile")}>
            Ver afinidad
          </Button>
          <Button
            accessibilityLabel={profile.visibility_status === "visible" ? "Pausar visibilidad" : "Hacer visible"}
            variant={profile.visibility_status === "visible" ? "secondary" : "primary"}
            onPress={() => saveMutation.mutate({ visibility_status: profile.visibility_status === "visible" ? "paused" : "visible" })}
          >
            {profile.visibility_status === "visible" ? "Pausar visibilidad" : "Hacer visible"}
          </Button>
        </>
      ) : null}
    </Screen>
  );
}

const styles = StyleSheet.create({
  stack: { gap: spacing.md },
  copy: { color: colors.subdued },
  bio: { minHeight: 112, textAlignVertical: "top" }
});
