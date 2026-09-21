import { useEffect, useRef, useState } from "react";
import {
  Link,
  useLocation,
  useNavigate,
} from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import "./Login.css";

export function Login() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const errorRef = useRef(null);

  const { login } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  const redirectTo = location.state?.from ?? "/";
  const successMessage =
    location.state?.successMessage ?? "";

  useEffect(() => {
    if (error && errorRef.current) {
      errorRef.current.focus();
    }
  }, [error]);

  async function handleSubmit(event) {
    event.preventDefault();

    setError("");
    setLoading(true);

    try {
      const result = await login(email, password);

      if (!result.success) {
        setError(result.message);
        return;
      }

      navigate(redirectTo, { replace: true });
    } catch (loginError) {
      console.error(
        "Unexpected error during login:",
        loginError
      );

      setError(
        "Ocorreu um erro inesperado ao tentar entrar. Tente novamente."
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="login-page">
      <section className="login-form-panel">
        <div className="login-content">
          <div className="login-brand">
            <span
              className="brand-mark"
              aria-hidden="true"
            >
              IC
            </span>

            <span className="brand-name">
              InvestiCore
            </span>
          </div>

          <p className="brand-full-name">
            Sistema de Controle de Investigação
            (Agência de Detetives)
          </p>

          <div className="login-header">
            <h1>Bem-vindo</h1>

            <p>
              Acesse sua conta para entrar no sistema
              de investigação.
            </p>
          </div>

          {successMessage && (
            <p
              className="login-success"
              role="status"
            >
              {successMessage}
            </p>
          )}

          <form
            className="login-form"
            onSubmit={handleSubmit}
          >
            <div className="form-field">
              <label htmlFor="email">
                E-mail
              </label>

              <input
                id="email"
                type="email"
                value={email}
                onChange={(event) =>
                  setEmail(event.target.value)
                }
                placeholder="Digite seu e-mail"
                autoComplete="email"
                required
              />
            </div>

            <div className="form-field">
              <label htmlFor="password">
                Senha
              </label>

              <input
                id="password"
                type="password"
                value={password}
                onChange={(event) =>
                  setPassword(event.target.value)
                }
                placeholder="Digite sua senha"
                autoComplete="current-password"
                required
              />
            </div>

            {error && (
              <p
                className="login-error"
                role="alert"
                ref={errorRef}
                tabIndex={-1}
              >
                {error}
              </p>
            )}

            <button
              className="login-button"
              type="submit"
              disabled={loading}
            >
              {loading
                ? "Entrando..."
                : "Entrar"}
            </button>

            <span
              className="sr-only"
              role="status"
              aria-live="polite"
            >
              {loading
                ? "Entrando, aguarde."
                : ""}
            </span>
          </form>

          <p className="login-footer">
            Ainda não possui uma conta?{" "}
            <Link to="/register">
              Criar conta
            </Link>
          </p>

          <p className="login-footer">
            Acesso restrito a usuários autorizados.
          </p>
        </div>
      </section>

      <aside className="login-info-panel">
        <div className="login-info-content">
          <span className="info-eyebrow">
            Sistema de Controle de Investigação
          </span>

          <h2>
            Informação certa.
            <br />
            Investigação precisa.
          </h2>

          <p>
            Um ambiente centralizado para apoiar o
            trabalho da agência, organizar investigações
            e proteger informações sensíveis.
          </p>
        </div>
      </aside>
    </main>
  );
}