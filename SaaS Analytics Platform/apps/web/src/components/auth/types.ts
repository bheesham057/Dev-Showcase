export type AuthSubmissionResult =
  | { status: "success"; message?: string }
  | { status: "error"; message: string }
  | { status: "simulated"; message: string };