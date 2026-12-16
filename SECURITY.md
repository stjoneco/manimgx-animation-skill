# Security

## Model

Scenes are ordinary Python executed locally by ManimGX. `validate_scene.py` flags imports of
network/process modules and other risky patterns, but it is **not** a sandbox: only render
scenes you have read or written yourself.

The skill needs no credentials. The only credential ManimGX can use is `FAL_KEY` for its
optional fal.ai voices; keep it in your environment, never in a scene file, and remember that
narration text is sent to that service when used.

## Reporting

If you find a vulnerability, please report it privately through GitHub's *Report a
vulnerability* button (Security tab) rather than in a public issue. This is a personal project
maintained on a best-effort basis, so there is no guaranteed response or fix; assess the code before use. Problems in ManimGX itself belong to
https://github.com/academa-labs/manimgx/security.
