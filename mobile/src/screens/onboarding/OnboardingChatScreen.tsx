import { useMutation, useQuery } from "@tanstack/react-query";
import type { NativeStackScreenProps } from "@react-navigation/native-stack";
import { useMemo, useState } from "react";
import { ActivityIndicator, KeyboardAvoidingView, Platform, StyleSheet, View } from "react-native";

import { AppText } from "../../components/AppText";
import { Button } from "../../components/Button";
import { ChatBubble } from "../../components/ChatBubble";
import { Screen } from "../../components/Screen";
import { StatusBanner } from "../../components/StatusBanner";
import { TextField } from "../../components/TextField";
import type { OnboardingStackParamList } from "../../navigation/types";
import { api } from "../../services/api/client";
import { useOnboardingStore } from "../../stores/onboardingStore";
import { colors, spacing } from "../../theme/tokens";
import type { InterviewQuestion, InterviewResponse } from "../../types/api";

type Props = NativeStackScreenProps<OnboardingStackParamList, "OnboardingChat">;

export function OnboardingChatScreen({ navigation }: Props) {
  const drafts = useOnboardingStore((state) => state.drafts);
  const setDraft = useOnboardingStore((state) => state.setDraft);
  const clearDrafts = useOnboardingStore((state) => state.clear);
  const [index, setIndex] = useState(0);
  const [error, setError] = useState<string | null>(null);

  const questionsQuery = useQuery({
    queryKey: ["interview", "questions"],
    queryFn: () => api.get<InterviewQuestion[]>("interview/questions/")
  });
  const responsesQuery = useQuery({
    queryKey: ["interview", "responses"],
    queryFn: () => api.get<InterviewResponse[]>("interview/responses/")
  });

  const responses: InterviewResponse[] = responsesQuery.data ?? [];
  const questions: InterviewQuestion[] = questionsQuery.data ?? [];
  const question = questions[index];
  const savedAnswer = useMemo(() => responses.find((item) => item.question_code === question?.code)?.answer_json.answer ?? "", [responses, question?.code]);
  const answer = question ? drafts[question.code] ?? savedAnswer : "";
  const progress = questions.length ? Math.round(((index + 1) / questions.length) * 100) : 0;

  const saveMutation = useMutation({
    mutationFn: ({ code, value }: { code: string; value: string }) => api.put(`interview/responses/${code}/`, { answer: value }),
    onSuccess: () => responsesQuery.refetch()
  });
  const submitMutation = useMutation({
    mutationFn: () => api.post("interview/submissions/"),
    onSuccess: () => {
      clearDrafts();
      navigation.replace("ProfileGenerating");
    }
  });

  async function next() {
    if (!question || answer.trim().length < 2) {
      setError("Escribe al menos una frase breve.");
      return;
    }
    setError(null);
    try {
      await saveMutation.mutateAsync({ code: question.code, value: answer.trim() });
      if (index < questions.length - 1) {
        setIndex(index + 1);
      } else {
        await submitMutation.mutateAsync();
      }
    } catch (exc) {
      setError(exc instanceof Error ? exc.message : "No se pudo guardar la respuesta.");
    }
  }

  if (questionsQuery.isLoading || responsesQuery.isLoading) {
    return (
      <Screen contentStyle={styles.center}>
        <ActivityIndicator color={colors.primary} accessibilityLabel="Cargando preguntas" />
      </Screen>
    );
  }

  return (
    <KeyboardAvoidingView style={styles.flex} behavior={Platform.OS === "ios" ? "padding" : undefined}>
      <Screen contentStyle={styles.root}>
        <View style={styles.progressRow}>
          <AppText variant="small" style={styles.progressText}>
            Pregunta {index + 1} de {questions.length}
          </AppText>
          <AppText variant="small" style={styles.progressText}>
            {progress}%
          </AppText>
        </View>
        <View style={styles.progressTrack}>
          <View style={[styles.progressFill, { width: `${progress}%` }]} />
        </View>
        <View style={styles.chat}>
          <ChatBubble text="Te voy a hacer 25 preguntas. No hay respuestas correctas; buscamos afinidad de forma orientativa." />
          {question ? <ChatBubble text={question.prompt} /> : null}
          {answer ? <ChatBubble text={answer} mine status="borrador" /> : null}
        </View>
        {error ? <StatusBanner tone="error" message={error} /> : null}
        <View style={styles.composer}>
          <TextField
            label="Tu respuesta"
            multiline
            value={answer}
            onChangeText={(value) => question && setDraft(question.code, value)}
            style={styles.input}
          />
          <View style={styles.actions}>
            <Button accessibilityLabel="Pregunta anterior" variant="secondary" disabled={index === 0 || saveMutation.isPending} onPress={() => setIndex(Math.max(0, index - 1))}>
              Anterior
            </Button>
            <Button accessibilityLabel={index === questions.length - 1 ? "Finalizar entrevista" : "Siguiente pregunta"} loading={saveMutation.isPending || submitMutation.isPending} onPress={next}>
              {index === questions.length - 1 ? "Finalizar" : "Siguiente"}
            </Button>
          </View>
        </View>
      </Screen>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  flex: { flex: 1 },
  root: { gap: spacing.md },
  center: { alignItems: "center", justifyContent: "center" },
  progressRow: { flexDirection: "row", justifyContent: "space-between" },
  progressText: { color: colors.subdued, fontWeight: "700" },
  progressTrack: { height: 8, borderRadius: 999, backgroundColor: colors.muted, overflow: "hidden" },
  progressFill: { height: 8, borderRadius: 999, backgroundColor: colors.accent },
  chat: { flex: 1, justifyContent: "flex-end" },
  composer: { gap: spacing.sm },
  input: { minHeight: 96, textAlignVertical: "top" },
  actions: { flexDirection: "row", gap: spacing.sm },
  error: { color: colors.destructive }
});
