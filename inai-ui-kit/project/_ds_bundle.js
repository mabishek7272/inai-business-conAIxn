/* @ds-bundle: {"namespace":"InaiDS","components":[{"name":"ContactCard","sourcePath":"components/general/ContactCard/ContactCard.jsx"},{"name":"GoldButton","sourcePath":"components/general/GoldButton/GoldButton.jsx"},{"name":"InaiLogo","sourcePath":"components/general/InaiLogo/InaiLogo.jsx"},{"name":"InputField","sourcePath":"components/general/InputField/InputField.jsx"},{"name":"LabelChip","sourcePath":"components/general/LabelChip/LabelChip.jsx"},{"name":"ScanButton","sourcePath":"components/general/ScanButton/ScanButton.jsx"},{"name":"Toast","sourcePath":"components/general/Toast/Toast.jsx"}],"sourceHashes":{"components/general/ContactCard/ContactCard.jsx":"c529ec5f129b","components/general/ContactCard/ContactCard.d.ts":"fe7afc1b626a","components/general/ContactCard/ContactCard.prompt.md":"463df97f2f07","components/general/GoldButton/GoldButton.jsx":"954367655fa9","components/general/GoldButton/GoldButton.d.ts":"0a28dac6d911","components/general/GoldButton/GoldButton.prompt.md":"be448f95186e","components/general/InaiLogo/InaiLogo.jsx":"420196f704eb","components/general/InaiLogo/InaiLogo.d.ts":"a4fe337721a9","components/general/InaiLogo/InaiLogo.prompt.md":"cc5219cd5403","components/general/InputField/InputField.jsx":"ab96153054d7","components/general/InputField/InputField.d.ts":"a4760d3b6291","components/general/InputField/InputField.prompt.md":"40345147acd5","components/general/LabelChip/LabelChip.jsx":"5c57da6559f2","components/general/LabelChip/LabelChip.d.ts":"67465c7919d9","components/general/LabelChip/LabelChip.prompt.md":"853df594b071","components/general/ScanButton/ScanButton.jsx":"432fe70a8f94","components/general/ScanButton/ScanButton.d.ts":"cd5441a137c0","components/general/ScanButton/ScanButton.prompt.md":"2429e9382f63","components/general/Toast/Toast.jsx":"32005fea0b19","components/general/Toast/Toast.d.ts":"657ea66f430e","components/general/Toast/Toast.prompt.md":"9e03ab56d810"},"inlinedExternals":[],"builtBy":"cc-design-sync"} */
"use strict";
var InaiDS = (() => {
  var __create = Object.create;
  var __defProp = Object.defineProperty;
  var __getOwnPropDesc = Object.getOwnPropertyDescriptor;
  var __getOwnPropNames = Object.getOwnPropertyNames;
  var __getProtoOf = Object.getPrototypeOf;
  var __hasOwnProp = Object.prototype.hasOwnProperty;
  var __esm = (fn, res, err) => function __init() {
    if (err) throw err[0];
    try {
      return fn && (res = (0, fn[__getOwnPropNames(fn)[0]])(fn = 0)), res;
    } catch (e) {
      throw err = [e], e;
    }
  };
  var __commonJS = (cb, mod) => function __require() {
    try {
      return mod || (0, cb[__getOwnPropNames(cb)[0]])((mod = { exports: {} }).exports, mod), mod.exports;
    } catch (e) {
      throw mod = 0, e;
    }
  };
  var __export = (target, all) => {
    for (var name in all)
      __defProp(target, name, { get: all[name], enumerable: true });
  };
  var __copyProps = (to, from, except, desc) => {
    if (from && typeof from === "object" || typeof from === "function") {
      for (let key of __getOwnPropNames(from))
        if (!__hasOwnProp.call(to, key) && key !== except)
          __defProp(to, key, { get: () => from[key], enumerable: !(desc = __getOwnPropDesc(from, key)) || desc.enumerable });
    }
    return to;
  };
  var __toESM = (mod, isNodeMode, target) => (target = mod != null ? __create(__getProtoOf(mod)) : {}, __copyProps(
    // If the importer is in node compatibility mode or this is not an ESM
    // file that has been converted to a CommonJS file using a Babel-
    // compatible transform (i.e. "__esModule" has not been set), then set
    // "default" to the CommonJS "module.exports" for node compatibility.
    isNodeMode || !mod || !mod.__esModule ? __defProp(target, "default", { value: mod, enumerable: true }) : target,
    mod
  ));
  var __toCommonJS = (mod) => __copyProps(__defProp({}, "__esModule", { value: true }), mod);

  // <define:import.meta.env>
  var init_define_import_meta_env = __esm({
    "<define:import.meta.env>"() {
    }
  });

  // shim:react-shim
  var require_react_shim = __commonJS({
    "shim:react-shim"(exports, module) {
      init_define_import_meta_env();
      var R = window.React;
      function jsx8(t, p, k) {
        return R.createElement(t, k === void 0 ? p : Object.assign({ key: k }, p));
      }
      module.exports = R;
      module.exports.jsx = jsx8;
      module.exports.jsxs = jsx8;
      module.exports.jsxDEV = jsx8;
      module.exports.Fragment = R.Fragment;
    }
  });

  // web-ds/dist/index.es.js
  var index_es_exports = {};
  __export(index_es_exports, {
    ContactCard: () => ContactCard,
    GoldButton: () => GoldButton,
    InaiLogo: () => InaiLogo,
    InputField: () => InputField,
    LabelChip: () => LabelChip,
    ScanButton: () => ScanButton,
    Toast: () => Toast
  });
  init_define_import_meta_env();
  var import_jsx_runtime = __toESM(require_react_shim(), 1);
  var import_jsx_runtime2 = __toESM(require_react_shim(), 1);
  var import_react = __toESM(require_react_shim(), 1);
  var import_react2 = __toESM(require_react_shim(), 1);
  var import_react3 = __toESM(require_react_shim(), 1);
  var import_jsx_runtime3 = __toESM(require_react_shim(), 1);
  var import_jsx_runtime4 = __toESM(require_react_shim(), 1);
  var import_jsx_runtime5 = __toESM(require_react_shim(), 1);
  var import_jsx_runtime6 = __toESM(require_react_shim(), 1);
  var import_jsx_runtime7 = __toESM(require_react_shim(), 1);
  function GoldButton({
    label,
    onPress,
    loading = false,
    disabled = false,
    variant = "primary",
    fullWidth = false
  }) {
    const className = [
      "inai-btn",
      `inai-btn--${variant}`,
      fullWidth ? "inai-btn--full" : "",
      disabled || loading ? "inai-btn--disabled" : ""
    ].filter(Boolean).join(" ");
    return /* @__PURE__ */ (0, import_jsx_runtime.jsx)(
      "button",
      {
        type: "button",
        className,
        onClick: onPress,
        disabled: disabled || loading,
        "aria-busy": loading || void 0,
        children: loading ? /* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { className: "inai-btn__spinner", "aria-label": "Loading" }) : label
      }
    );
  }
  function LabelChip({
    label,
    selected = false,
    onPress,
    colour,
    size = "md"
  }) {
    const className = [
      "inai-chip",
      size === "sm" ? "inai-chip--sm" : "",
      selected ? "inai-chip--selected" : ""
    ].filter(Boolean).join(" ");
    const style = colour ? { ["--inai-chip-color"]: colour } : void 0;
    return /* @__PURE__ */ (0, import_jsx_runtime2.jsx)("button", { type: "button", className, style, onClick: onPress, children: label });
  }
  var toKebabCase = (string) => string.replace(/([a-z0-9])([A-Z])/g, "$1-$2").toLowerCase();
  var mergeClasses = (...classes) => classes.filter((className, index, array) => {
    return Boolean(className) && className.trim() !== "" && array.indexOf(className) === index;
  }).join(" ").trim();
  var defaultAttributes = {
    xmlns: "http://www.w3.org/2000/svg",
    width: 24,
    height: 24,
    viewBox: "0 0 24 24",
    fill: "none",
    stroke: "currentColor",
    strokeWidth: 2,
    strokeLinecap: "round",
    strokeLinejoin: "round"
  };
  var Icon = (0, import_react3.forwardRef)(
    ({
      color = "currentColor",
      size = 24,
      strokeWidth = 2,
      absoluteStrokeWidth,
      className = "",
      children,
      iconNode,
      ...rest
    }, ref) => {
      return (0, import_react3.createElement)(
        "svg",
        {
          ref,
          ...defaultAttributes,
          width: size,
          height: size,
          stroke: color,
          strokeWidth: absoluteStrokeWidth ? Number(strokeWidth) * 24 / Number(size) : strokeWidth,
          className: mergeClasses("lucide", className),
          ...rest
        },
        [
          ...iconNode.map(([tag, attrs]) => (0, import_react3.createElement)(tag, attrs)),
          ...Array.isArray(children) ? children : [children]
        ]
      );
    }
  );
  var createLucideIcon = (iconName, iconNode) => {
    const Component = (0, import_react2.forwardRef)(
      ({ className, ...props }, ref) => (0, import_react2.createElement)(Icon, {
        ref,
        iconNode,
        className: mergeClasses(`lucide-${toKebabCase(iconName)}`, className),
        ...props
      })
    );
    Component.displayName = `${iconName}`;
    return Component;
  };
  var Camera = createLucideIcon("Camera", [
    [
      "path",
      {
        d: "M14.5 4h-5L7 7H4a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V9a2 2 0 0 0-2-2h-3l-2.5-3z",
        key: "1tc9qg"
      }
    ],
    ["circle", { cx: "12", cy: "13", r: "3", key: "1vg3eu" }]
  ]);
  var EyeOff = createLucideIcon("EyeOff", [
    [
      "path",
      {
        d: "M10.733 5.076a10.744 10.744 0 0 1 11.205 6.575 1 1 0 0 1 0 .696 10.747 10.747 0 0 1-1.444 2.49",
        key: "ct8e1f"
      }
    ],
    ["path", { d: "M14.084 14.158a3 3 0 0 1-4.242-4.242", key: "151rxh" }],
    [
      "path",
      {
        d: "M17.479 17.499a10.75 10.75 0 0 1-15.417-5.151 1 1 0 0 1 0-.696 10.75 10.75 0 0 1 4.446-5.143",
        key: "13bj9a"
      }
    ],
    ["path", { d: "m2 2 20 20", key: "1ooewy" }]
  ]);
  var Eye = createLucideIcon("Eye", [
    [
      "path",
      {
        d: "M2.062 12.348a1 1 0 0 1 0-.696 10.75 10.75 0 0 1 19.876 0 1 1 0 0 1 0 .696 10.75 10.75 0 0 1-19.876 0",
        key: "1nclc0"
      }
    ],
    ["circle", { cx: "12", cy: "12", r: "3", key: "1v7zrd" }]
  ]);
  function InputField({
    label,
    error,
    hint,
    isPassword = false,
    placeholder,
    value,
    onChangeText
  }) {
    const [focused, setFocused] = (0, import_react.useState)(false);
    const [show, setShow] = (0, import_react.useState)(false);
    const wrapClass = [
      "inai-field__wrap",
      focused ? "inai-field__wrap--focused" : "",
      error ? "inai-field__wrap--error" : ""
    ].filter(Boolean).join(" ");
    return /* @__PURE__ */ (0, import_jsx_runtime3.jsxs)("div", { className: "inai-field", children: [
      label && /* @__PURE__ */ (0, import_jsx_runtime3.jsx)("label", { className: "inai-field__label", children: label }),
      /* @__PURE__ */ (0, import_jsx_runtime3.jsxs)("div", { className: wrapClass, children: [
        /* @__PURE__ */ (0, import_jsx_runtime3.jsx)(
          "input",
          {
            className: "inai-field__input",
            type: isPassword && !show ? "password" : "text",
            placeholder,
            value,
            onChange: (e) => onChangeText?.(e.target.value),
            onFocus: () => setFocused(true),
            onBlur: () => setFocused(false)
          }
        ),
        isPassword && /* @__PURE__ */ (0, import_jsx_runtime3.jsx)(
          "button",
          {
            type: "button",
            className: "inai-field__eye",
            onClick: () => setShow((s) => !s),
            "aria-label": show ? "Hide password" : "Show password",
            children: show ? /* @__PURE__ */ (0, import_jsx_runtime3.jsx)(EyeOff, { size: 18 }) : /* @__PURE__ */ (0, import_jsx_runtime3.jsx)(Eye, { size: 18 })
          }
        )
      ] }),
      error && /* @__PURE__ */ (0, import_jsx_runtime3.jsx)("div", { className: "inai-field__error", children: error }),
      hint && !error && /* @__PURE__ */ (0, import_jsx_runtime3.jsx)("div", { className: "inai-field__hint", children: hint })
    ] });
  }
  function ScanButton({ onPress, fullWidth = true, label = "Scan Card" }) {
    const style = fullWidth ? void 0 : { width: "auto" };
    return /* @__PURE__ */ (0, import_jsx_runtime4.jsxs)("button", { type: "button", className: "inai-scan", style, onClick: onPress, children: [
      /* @__PURE__ */ (0, import_jsx_runtime4.jsx)("span", { className: "inai-scan__shimmer", "aria-hidden": "true" }),
      /* @__PURE__ */ (0, import_jsx_runtime4.jsx)(Camera, { size: 22, color: "var(--inai-bg-primary)" }),
      /* @__PURE__ */ (0, import_jsx_runtime4.jsx)("span", { className: "inai-scan__label", children: label })
    ] });
  }
  function Toast({ message, type = "info" }) {
    return /* @__PURE__ */ (0, import_jsx_runtime5.jsx)("div", { className: `inai-toast inai-toast--${type}`, role: "status", children: message });
  }
  function InaiLogo({ size = "md", showTagline = false }) {
    return /* @__PURE__ */ (0, import_jsx_runtime6.jsxs)("div", { className: `inai-logo inai-logo--${size}`, children: [
      /* @__PURE__ */ (0, import_jsx_runtime6.jsx)("span", { className: "inai-logo__mark", children: "INAI" }),
      showTagline && /* @__PURE__ */ (0, import_jsx_runtime6.jsx)("span", { className: "inai-logo__tag", children: "BUILD CONNECTION" })
    ] });
  }
  function initials(name) {
    if (!name) return "?";
    return name.split(" ").slice(0, 2).map((w) => w[0]).join("").toUpperCase();
  }
  function shortDate(iso) {
    const d = new Date(iso);
    if (Number.isNaN(d.getTime())) return "";
    return d.toLocaleDateString("en-IN", { day: "numeric", month: "short" });
  }
  function ContactCard({
    contact,
    onPress,
    selectable = false,
    selected = false,
    onSelect
  }) {
    const labels = contact.labels ?? [];
    const className = ["inai-contact-card", selected ? "inai-contact-card--selected" : ""].filter(Boolean).join(" ");
    return /* @__PURE__ */ (0, import_jsx_runtime7.jsxs)("div", { className, onClick: selectable ? onSelect : onPress, role: "button", children: [
      /* @__PURE__ */ (0, import_jsx_runtime7.jsx)("span", { className: "inai-contact-card__accent", "aria-hidden": "true" }),
      /* @__PURE__ */ (0, import_jsx_runtime7.jsx)("div", { className: "inai-contact-card__avatar", children: initials(contact.name) }),
      /* @__PURE__ */ (0, import_jsx_runtime7.jsxs)("div", { className: "inai-contact-card__info", children: [
        /* @__PURE__ */ (0, import_jsx_runtime7.jsx)("div", { className: "inai-contact-card__name", children: contact.name ?? "Unknown" }),
        contact.company && /* @__PURE__ */ (0, import_jsx_runtime7.jsx)("div", { className: "inai-contact-card__company", children: contact.company }),
        contact.job_title && /* @__PURE__ */ (0, import_jsx_runtime7.jsx)("div", { className: "inai-contact-card__title", children: contact.job_title }),
        labels.length > 0 && /* @__PURE__ */ (0, import_jsx_runtime7.jsxs)("div", { className: "inai-contact-card__labels", children: [
          labels.slice(0, 2).map((l) => /* @__PURE__ */ (0, import_jsx_runtime7.jsx)(LabelChip, { label: l.name, colour: l.colour, size: "sm" }, l.id)),
          labels.length > 2 && /* @__PURE__ */ (0, import_jsx_runtime7.jsxs)("span", { className: "inai-contact-card__more", children: [
            "+",
            labels.length - 2
          ] })
        ] })
      ] }),
      /* @__PURE__ */ (0, import_jsx_runtime7.jsxs)("div", { className: "inai-contact-card__right", children: [
        /* @__PURE__ */ (0, import_jsx_runtime7.jsx)("span", { className: "inai-contact-card__date", children: shortDate(contact.created_at) }),
        selectable && /* @__PURE__ */ (0, import_jsx_runtime7.jsx)(
          "span",
          {
            className: [
              "inai-contact-card__checkbox",
              selected ? "inai-contact-card__checkbox--selected" : ""
            ].filter(Boolean).join(" "),
            children: selected ? "\u2713" : ""
          }
        )
      ] })
    ] });
  }
  return __toCommonJS(index_es_exports);
})();
/*! Bundled license information:

lucide-react/dist/esm/shared/src/utils.js:
  (**
   * @license lucide-react v0.460.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/defaultAttributes.js:
  (**
   * @license lucide-react v0.460.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/Icon.js:
  (**
   * @license lucide-react v0.460.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/createLucideIcon.js:
  (**
   * @license lucide-react v0.460.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/camera.js:
  (**
   * @license lucide-react v0.460.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/eye-off.js:
  (**
   * @license lucide-react v0.460.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/eye.js:
  (**
   * @license lucide-react v0.460.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/lucide-react.js:
  (**
   * @license lucide-react v0.460.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)
*/
window.InaiDS=InaiDS.__dsMainNs?Object.assign({},InaiDS,InaiDS.__dsMainNs,{__dsMainNs:undefined}):InaiDS;
