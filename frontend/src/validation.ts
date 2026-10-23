import * as v from "valibot";
import type { Ref } from "vue";

/** Keep Vuetify's field-level feedback while Valibot owns the validation rules. */
function rulesFor(schema: v.GenericSchema) {
  return [
    (value: unknown): true | string => {
      const result = v.safeParse(schema, value);
      return result.success ? true : (result.issues[0]?.message ?? "Giá trị không hợp lệ.");
    },
  ];
}

const emailSchema = v.pipe(
  v.string("Vui lòng nhập email."),
  v.trim(),
  v.nonEmpty("Vui lòng nhập email."),
  v.email("Email không hợp lệ."),
  v.maxLength(254, "Email không được quá 254 ký tự."),
);

const fullNameSchema = v.pipe(
  v.string("Vui lòng nhập họ và tên."),
  v.trim(),
  v.nonEmpty("Vui lòng nhập họ và tên."),
  v.maxLength(150, "Họ và tên không được quá 150 ký tự."),
);

const newPasswordSchema = v.pipe(
  v.string("Vui lòng nhập mật khẩu mới."),
  v.nonEmpty("Vui lòng nhập mật khẩu mới."),
  v.minLength(12, "Mật khẩu phải có ít nhất 12 ký tự."),
  v.maxLength(1024, "Mật khẩu không được quá 1024 ký tự."),
);

export const emailRules = rulesFor(emailSchema);
export const fullNameRules = rulesFor(fullNameSchema);
export const newPasswordRules = rulesFor(newPasswordSchema);

// Creating an account has a tighter password limit than changing or resetting one.
export const accountPasswordRules = rulesFor(
  v.pipe(newPasswordSchema, v.maxLength(255, "Mật khẩu không được quá 255 ký tự.")),
);

export const loginPasswordRules = rulesFor(
  v.pipe(
    v.string("Vui lòng nhập mật khẩu."),
    v.nonEmpty("Vui lòng nhập mật khẩu."),
    v.maxLength(1024, "Mật khẩu không được quá 1024 ký tự."),
  ),
);

export const currentPasswordRules = rulesFor(
  v.pipe(
    v.string("Vui lòng nhập mật khẩu hiện tại."),
    v.nonEmpty("Vui lòng nhập mật khẩu hiện tại."),
    v.maxLength(1024, "Mật khẩu không được quá 1024 ký tự."),
  ),
);

export function confirmPasswordRules(
  password: Ref<string>,
  requiredMessage = "Vui lòng nhập lại mật khẩu mới.",
) {
  return rulesFor(
    v.pipe(
      v.string(requiredMessage),
      v.nonEmpty(requiredMessage),
      v.check((value) => value === password.value, "Mật khẩu nhập lại không khớp."),
    ),
  );
}

export function changedPasswordRules(currentPassword: Ref<string>) {
  return rulesFor(
    v.pipe(
      newPasswordSchema,
      v.check(
        (value) => value !== currentPassword.value,
        "Mật khẩu mới phải khác mật khẩu hiện tại.",
      ),
    ),
  );
}
