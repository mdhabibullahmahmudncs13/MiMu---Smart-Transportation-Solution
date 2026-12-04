"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { AlertCircle } from "lucide-react";
import { Navbar } from "@/components/Navbar";
import { Footer } from "@/components/Footer";
import { Button } from "@/components/Button";
import { GoogleSignInButton } from "@/components/GoogleSignInButton";
import { api } from "@/lib/api";

export default function LoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleGoogleToken = async (idToken: string) => {
    setError("");
    setLoading(true);
    try {
      const data = await api.googleAuth({ id_token: idToken });
      if (data.user.role === "admin") {
        router.push("/admin");
      } else if (data.user.role === "business") {
        router.push("/business");
      } else {
        router.push("/");
      }
    } catch (err: any) {
      setError(err.message || "Google sign-in failed");
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      await api.login({ email, password });
      const me = await api.getMe();
      if (me.role === "admin") {
        router.push("/admin");
      } else if (me.role === "business") {
        router.push("/business");
      } else {
        router.push("/");
      }
    } catch (err: any) {
      setError(err.message || "Failed to sign in");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex-1 flex flex-col bg-canvas">
      <Navbar />

      <main
        id="main-content"
        className="flex-1 flex items-center justify-center px-4 py-12 tablet:py-section"
      >
        <div className="w-full max-w-[460px] bg-canvas p-6 tablet:p-8 rounded-md border border-hairline shadow-card-float">
          <div className="border-b border-hairline-soft pb-4">
            <h1 className="text-[1.375rem] font-semibold leading-[1.18] tracking-[-0.44px] text-ink">
              Welcome to MiMu
            </h1>
            <p className="text-sm text-muted mt-1.5">
              Sign in to access your business or operations dashboard
            </p>
          </div>

          {error && (
            <div
              role="alert"
              className="mt-5 p-3.5 bg-red-50 text-error text-sm rounded-sm border border-error/25 flex items-start gap-2.5"
            >
              <AlertCircle
                aria-hidden="true"
                className="w-4 h-4 mt-0.5 shrink-0"
              />
              <span>{error}</span>
            </div>
          )}

          <form onSubmit={handleSubmit} className="mt-6 space-y-5">
            {/* Google Sign-In */}
            <GoogleSignInButton
              onToken={handleGoogleToken}
              text="signin_with"
              disabled={loading}
            />

            <div className="relative my-4">
              <div className="absolute inset-0 flex items-center">
                <div className="w-full border-t border-hairline-soft" />
              </div>
              <div className="relative flex justify-center text-xs">
                <span className="bg-canvas px-4 text-muted">or</span>
              </div>
            </div>

            <div>
              <label
                htmlFor="login-email"
                className="block text-sm font-medium text-ink mb-1.5"
              >
                Email address <span aria-hidden="true">*</span>
              </label>
              <input
                id="login-email"
                name="email"
                type="email"
                required
                autoComplete="email"
                autoCorrect="off"
                autoCapitalize="none"
                spellCheck={false}
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="name@company.com"
                className="mimu-input"
              />
              <div className="mimu-error-msg">
                <AlertCircle aria-hidden="true" className="w-4 h-4 shrink-0" />
                <span>Enter a valid email address (e.g. name@company.com).</span>
              </div>
            </div>

            <div>
              <label
                htmlFor="login-password"
                className="block text-sm font-medium text-ink mb-1.5"
              >
                Password <span aria-hidden="true">*</span>
              </label>
              <input
                id="login-password"
                name="password"
                type="password"
                required
                autoComplete="current-password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Enter your password"
                className="mimu-input"
              />
              <div className="mimu-error-msg">
                <AlertCircle aria-hidden="true" className="w-4 h-4 shrink-0" />
                <span>Please enter your password.</span>
              </div>
            </div>

            <Button
              type="submit"
              variant="primary"
              className="w-full"
              disabled={loading}
            >
              {loading ? "Signing in..." : "Continue"}
            </Button>
          </form>

          <p className="mt-6 pt-5 border-t border-hairline-soft text-center text-sm text-muted">
            Don&apos;t have an account?{" "}
            <Link
              href="/register"
              className="text-primary font-medium hover:underline"
            >
              Create an account
            </Link>
          </p>
        </div>
      </main>

      <Footer />
    </div>
  );
}
