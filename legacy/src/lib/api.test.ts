import { expect, test } from "bun:test";
import { buildAiSdkProviderOptions, shouldOmitTemperature } from "./api";

test("Claude 5.5 models use effort without manual thinking budgets", () => {
  for (const level of ["off", "low", "medium", "high"] as const) {
    for (const family of ["opus", "sonnet", "haiku"]) {
      expect(buildAiSdkProviderOptions(`claude-${family}-5-5`, level)).toEqual({
        anthropic: { effort: level === "off" ? "low" : level },
      });
      for (const id of [`claude-${family}-5-5`, `anthropic/claude-${family}-5.5`, `anthropic/claude-${family}-5-5`]) {
        expect(shouldOmitTemperature(id, level)).toBe(true);
      }
    }
  }
});

test("Claude Fable 5.2 and Claude 5.6 use effort and omits temperature", () => {
  for (const level of ["off", "low", "medium", "high"] as const) {
    expect(buildAiSdkProviderOptions("claude-fable-5-2", level)).toEqual({
      anthropic: { effort: level === "off" ? "low" : level },
    });
    for (const id of ["claude-fable-5-2", "anthropic/claude-fable-5.2", "claude-opus-5-6", "claude-sonnet-5-6", "anthropic/claude-sonnet-5.6", "anthropic/claude-opus-5.6"]) {
      expect(shouldOmitTemperature(id, level)).toBe(true);
    }
  }
});

test("GPT 6 Luna, Sol, and 6.1 Terra retain reasoning and omit temperature", () => {
  for (const id of ["gpt-6-luna", "gpt-6-sol", "gpt-6.1-terra", "gpt-6.2-astra", "gpt-6.2-sol"]) {
    expect(buildAiSdkProviderOptions(id, "high")?.openai).toEqual({ reasoningEffort: "high" });
    expect(shouldOmitTemperature(id, "off")).toBe(true);
  }
});

test("GPT 5.6 Luna omits temperature even when thinking options are off", () => {
  for (const id of ["gpt-5.6-luna", "openai/gpt-5.6-luna"]) {
    for (const level of ["off", "low", "medium", "high"] as const) {
      expect(shouldOmitTemperature(id, level)).toBe(true);
    }
  }
  expect(buildAiSdkProviderOptions("gpt-5.6-luna", "off")).toBeUndefined();
  expect(shouldOmitTemperature("deepseek-v4-flash-free", "off")).toBe(false);
});
