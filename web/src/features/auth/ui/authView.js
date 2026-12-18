// Sign in / register screen. One form, toggled mode.
import { h, mount } from "../../../shared/lib/dom.js";
import { session } from "../model/session.js";

export function renderAuth({ onDone }) {
  let mode = "login";
  let error = "";
  let busy = false;

  function draw() {
    const email = h("input", { id: "email", type: "email", required: true, autocomplete: "email",
                               placeholder: "you@example.com", inputmode: "email" });
    const password = h("input", { id: "password", type: "password", required: true,
                                  autocomplete: mode === "login" ? "current-password" : "new-password",
                                  placeholder: "At least 8 characters", minlength: "8" });
    const submit = h("button", { type: "submit", class: "primary", disabled: busy },
                     busy ? "Please wait…" : mode === "login" ? "Sign in" : "Create account");

    const form = h("form", {
      class: "card form",
      onsubmit: async (e) => {
        e.preventDefault();
        error = "";
        busy = true;
        draw();
        try {
          if (mode === "login") await session.login(email.value.trim(), password.value);
          else await session.register(email.value.trim(), password.value);
          onDone?.();
        } catch (err) {
          error = err.message;
          busy = false;
          draw();
        }
      },
    }, [
      h("label", { for: "email" }, "Email"),
      email,
      h("label", { for: "password" }, "Password"),
      password,
      error ? h("p", { class: "error", role: "alert" }, error) : null,
      submit,
    ]);

    mount(
      h("header", { class: "head" }, [
        h("h1", {}, mode === "login" ? "Sign in" : "Create an account"),
        h("p", { class: "sub" }, "Your lists are private to your account."),
      ]),
      form,
      h("p", { class: "switch" }, [
        mode === "login" ? "No account yet?" : "Already registered?",
        " ",
        h("button", { class: "link", type: "button", onclick: () => { mode = mode === "login" ? "register" : "login"; error = ""; draw(); } },
          mode === "login" ? "Create one" : "Sign in"),
      ]),
    );
  }

  draw();
}
