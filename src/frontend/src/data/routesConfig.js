import { MENU_BY_ROLE } from "./menuConfig";

export const PROTECTED_ROUTES = Object.entries(MENU_BY_ROLE).flatMap(
  ([role, items]) => items.map((item) => ({ role, ...item }))
);
