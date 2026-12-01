import { z } from "zod";

export const Signup = z.object({
  email: z.string().email({ message: "Enter a valid email address" }),
  age: z.number().int().min(13),
  plan: z.enum(["free", "pro"]).default("free"),
});

export type Signup = z.infer<typeof Signup>;

export type SignupResult =
  | { ok: true; data: Signup }
  | { ok: false; messages: string[] };

export function validateSignup(input: unknown): SignupResult {
  const result = Signup.safeParse(input);
  if (!result.success) {
    return {
      ok: false,
      messages: result.error.errors.map((e) => `${e.path.join(".")}: ${e.message}`),
    };
  }
  return { ok: true, data: result.data };
}

export function fieldErrors(input: unknown): Record<string, string[] | undefined> {
  const result = Signup.safeParse(input);
  return result.success ? {} : result.error.flatten().fieldErrors;
}
