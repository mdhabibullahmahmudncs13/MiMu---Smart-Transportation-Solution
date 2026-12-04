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

export default function RegisterPage() {
  const router = useRouter();
  const [name, setName] = useState("");
  const [phone, setPhone] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [role, setRole] = useState("business");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleGoogleToken = async (idToken: string) => {
    setError("");
    setLoading(true);
    try {
      const data = await api.googleAuth({ id_token: idToken, role });
      if (data.user.role === "business") {
        router.push("/business");
      } else {
        router.push("/");
      }
    } catch (err: any) {
      setError(err.message || "Google sign-up failed");
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      await api.register({
        name,
        phone,
        email,
        password,
        role,
      });

      await api.login({ email, password });
      if (role === "business") {
        router.push("/business");
      } else {
        router.push("/");
      }
    } catch (err: any) {
      setError(err.message || "Registration failed");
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
        <div className="w-full max-w-[480px] bg-canvas p-6 tablet:p-8 rounded-md border border-hairline shadow-card-float">
          <div className="border-b border-hairline-soft pb-4">
            <h1 className="text-[1.375rem] font-semibold leading-[1.18] tracking-[-0.44px] text-ink">
              Create your MiMu account
            </h1>
            <p className="text-sm text-muted mt-1.5">
              Join the urban transit and commercial fleet marketplace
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
            {/* Google Sign-Up */}
            <GoogleSignInButton
              onToken={handleGoogleToken}
              text="signup_with"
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
                htmlFor="reg-name"
                className="block text-sm font-medium text-ink mb-1.5"
              >
                Full name or company name <span aria-hidden="true">*</span>
              </label>
              <input
                id="reg-name"
                name="name"
                type="text"
                required
                autoComplete="name"
                value={name}
                onChange={(e) => setName(e.target.value)}
                placeholder="Rahim Logistics / ABC Construction"
                className="mimu-input"
              />
              <div className="mimu-error-msg">
                <AlertCircle aria-hidden="true" className="w-4 h-4 shrink-0" />
                <span>Please enter your full name or company name.</span>
              </div>
            </div>

            <div>
              <label
                htmlFor="reg-phone"
                className="block text-sm font-medium text-ink mb-1.5"
              >
                Phone number <span aria-hidden="true">*</span>
              </label>
              <input
                id="reg-phone"
                name="phone"
                type="tel"
                required
                autoComplete="tel"
                inputMode="tel"
                value={phone}
                onChange={(e) => setPhone(e.target.value)}
                placeholder="01712345678"
                className="mimu-input"
              />
              <div className="mimu-error-msg">
                <AlertCircle aria-hidden="true" className="w-4 h-4 shrink-0" />
                <span>Please enter a valid phone number.</span>
              </div>
            </div>

            <div>
              <label
                htmlFor="reg-email"
                className="block text-sm font-medium text-ink mb-1.5"
              >
                Email address <span aria-hidden="true">*</span>
              </label>
              <input
                id="reg-email"
                name="email"
                type="email"
                required
                autoComplete="email"
                autoCorrect="off"
                autoCapitalize="none"
                spellCheck={false}
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="contact@company.com"
                className="mimu-input"
              />
              <div className="mimu-error-msg">
                <AlertCircle aria-hidden="true" className="w-4 h-4 shrink-0" />
                <span>Enter an email address in the format name@company.com.</span>
              </div>
            </div>

            <div>
              <label
                htmlFor="reg-password"
                className="block text-sm font-medium text-ink mb-1"
              >
                Password <span aria-hidden="true">*</span>
              </label>
              <span
                id="reg-password-hint"
                className="block text-xs text-muted mb-1.5"
              >
                Minimum 6 characters
              </span>
              <input
                id="reg-password"
                name="password"
                type="password"
                required
                minLength={6}
                autoComplete="new-password"
                aria-describedby="reg-password-hint"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="At least 6 characters"
                className="mimu-input"
              />
              <div className="mimu-error-msg">
                <AlertCircle aria-hidden="true" className="w-4 h-4 shrink-0" />
                <span>Password must be at least 6 characters.</span>
              </div>
            </div>

            <div>
              <label
                htmlFor="reg-role"
                className="block text-sm font-medium text-ink mb-1.5"
              >
                Account role
              </label>
              <select
                id="reg-role"
                name="role"
                value={role}
                onChange={(e) => setRole(e.target.value)}
                className="mimu-input"
              >
                <option value="business">
                  Business (Post rental jobs &amp; hire fleets)
                </option>
                <option value="owner">
                  Vehicle Owner (Heavy vehicle fleet operator)
                </option>
                <option value="rider">Rider (Personal commute)</option>
              </select>
            </div>

            <Button
              type="submit"
              variant="primary"
              className="w-full"
              disabled={loading}
            >
              {loading ? "Creating account..." : "Agree and continue"}
            </Button>
          </form>

          <p className="mt-6 pt-5 border-t border-hairline-soft text-center text-sm text-muted">
            Already have an account?{" "}
            <Link
              href="/login"
              className="text-primary font-medium hover:underline"
            >
              Sign in
            </Link>
          </p>
        </div>
      </main>

      <Footer />
    </div>
  );
}
