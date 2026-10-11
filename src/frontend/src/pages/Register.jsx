import { useEffect, useRef, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { registerRequest } from "../lib/api";
import { PasswordInput } from "../components/PasswordInput";
import "./Register.css";

// Espelha a validação de nome do backend (RegisterRequest.validate_name,
// em src/backend/app/auth/schemas.py).
const NAME_PATTERN = /^[\p{L}\s'-]+$/u;
const MIN_PASSWORD_LENGTH = 8;

export function Register() {
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [passwordConfirmation, setPasswordConfirmation] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const errorRef = useRef(null);
  const navigate = useNavigate();

  useEffect(() => {
    if (error && errorRef.current) {
      errorRef.current.focus();
    }
  }, [error]);

  async function handleSubmit(event) {
    event.preventDefault();

    setError("");

    if (!NAME_PATTERN.test(name.trim())) {
      setError(
        "O nome deve conter apenas letras, espaços, hífens ou apóstrofos.",
      );
      return;
    }

    if (password !== passwordConfirmation) {
      setError("As senhas informadas não coincidem.");
      return;
    }

    setLoading(true);

    try {
      const result = await registerRequest(
        name,
        email,
        password
      );

      if (!result.success) {
        setError(result.message);
        return;
      }

      navigate("/login", {
        replace: true,
        state: {
          successMessage:
            "Cadastro realizado com sucesso. Agora entre na sua conta.",
        },
      });
    } catch (registerError) {
      console.error(
        "Unexpected error during registration:",
        registerError
      );

      setError(
        "Ocorreu um erro inesperado ao criar a conta. Tente novamente."
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="register-page">
      <section className="register-form-panel">
        <div className="register-content">
          <div className="register-brand">
            <img 
              src="/investicore-logo-transparent.png" 
              alt="InvestiCore" 
              className="register-brand-img" 
            />
          </div>
             
          <p className="register-brand-full-name">
            Sistema de Controle de Investigação <br />  
            (Agência de Detetives)
          </p>

          <div className="register-header">
            <h1>Criar conta</h1>

            <p>
              Cadastre-se para acessar o sistema de investigação.
            </p>
          </div>

          <form
            className="register-form"
            onSubmit={handleSubmit}
          >
            <div className="register-form-field">
              <label htmlFor="name">
                Nome completo
              </label>

              <input
                id="name"
                type="text"
                value={name}
                onChange={(event) =>
                  setName(event.target.value)
                }
                placeholder="Digite seu nome completo"
                autoComplete="name"
                minLength={2}
                maxLength={120}
                aria-describedby="name-hint"
                autoFocus
                required
              />

              <p className="password-hint" id="name-hint">
                Use apenas letras, espaços, hífens ou apóstrofos.
              </p>
            </div>

            <div className="register-form-field">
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

            <div className="register-form-field">
              <label htmlFor="password">
                Senha
              </label>

              <PasswordInput
                id="password"
                value={password}
                onChange={(event) =>
                  setPassword(event.target.value)
                }
                placeholder="Digite sua senha"
                autoComplete="new-password"
                minLength={MIN_PASSWORD_LENGTH}
                maxLength={128}
                aria-describedby="password-hint"
                required
              />

              <p className="password-hint" id="password-hint">
                A senha deve possuir de 8 a 128 caracteres.
              </p>
            </div>

            <div className="register-form-field">
              <label htmlFor="passwordConfirmation">
                Confirmar senha
              </label>

              <PasswordInput
                id="passwordConfirmation"
                value={passwordConfirmation}
                onChange={(event) =>
                  setPasswordConfirmation(
                    event.target.value
                  )
                }
                placeholder="Digite sua senha novamente"
                autoComplete="new-password"
                minLength={MIN_PASSWORD_LENGTH}
                maxLength={128}
                required
              />
            </div>

            {error && (
              <p
                className="register-error"
                role="alert"
                ref={errorRef}
                tabIndex={-1}
              >
                {error}
              </p>
            )}

            <button
              className="register-button"
              type="submit"
              disabled={loading}
            >
              {loading
                ? "Criando conta..."
                : "Criar conta"}
            </button>

            <span
              className="sr-only"
              role="status"
              aria-live="polite"
            >
              {loading
                ? "Criando conta, aguarde."
                : ""}
            </span>
          </form>

          <p className="register-footer">
            Já possui uma conta?{" "}
            <Link to="/login">
              Entrar
            </Link>
          </p>
        </div>
      </section>

      <aside className="register-info-panel">
        <div className="register-info-content">
          <span className="register-info-eyebrow">
            Sistema de Controle de Investigação
          </span>

          <h2>
            Informação segura.
            <br />
            Acesso responsável.
          </h2>

          <p>
            Crie sua conta para solicitar e acompanhar serviços
            de investigação de forma centralizada e segura.
          </p>
        </div>
      </aside>
    </main>
  );
}