import js from '@eslint/js'
import reactHooks from 'eslint-plugin-react-hooks'
import reactRefresh from 'eslint-plugin-react-refresh'
import globals from 'globals'
import tseslint from 'typescript-eslint'

export default tseslint.config(
  { ignores: ['dist', 'node_modules'] },
  {
    files: ['**/*.{ts,tsx}'],
    extends: [js.configs.recommended, ...tseslint.configs.strict],
    languageOptions: { ecmaVersion: 2023, globals: { ...globals.browser, ...globals.node } },
    plugins: { 'react-hooks': reactHooks, 'react-refresh': reactRefresh },
    rules: {
      ...reactHooks.configs.recommended.rules,
      'react-refresh/only-export-components': ['warn', { allowConstantExport: true }],
      'no-restricted-syntax': ['error', { selector: "JSXAttribute[name.name='dangerouslySetInnerHTML']", message: 'Render text as text.' }],
    },
  },
  // Vendored shadcn/React Bits files export variants and helpers next to components.
  { files: ['src/components/ui/**', 'src/components/reactbits/**'], rules: { 'react-refresh/only-export-components': 'off' } },
  // React Bits is vendored as published: its imperative animation loops mirror props into refs
  // during render by design. Our own code stays under the full React Compiler rule set.
  { files: ['src/components/reactbits/**'], rules: { 'react-hooks/refs': 'off', 'react-hooks/purity': 'off', 'react-hooks/set-state-in-render': 'off', 'react-hooks/immutability': 'off', 'react-hooks/set-state-in-effect': 'off' } },
)
