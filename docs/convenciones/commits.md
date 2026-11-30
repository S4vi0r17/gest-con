# Commits

`tipo(ámbito): mensaje en español`.

Tipos: `feat`, `fix`, `docs`, `test`, `refactor`, `style`, `chore`, `build`.

| Ámbito | Qué cubre |
|---|---|
| `backend` | `backend/` |
| `frontend` | `frontend/` |
| `corpus` | `corpus/`: markdown ficticios y `gitlab.yaml` |
| `evaluacion` | `evaluacion/` |
| `informe` | `informe/` |
| `mockups` | `mockups/` |
| `docs` | `docs/`, `README.md`, `AGENTS.md` |
| `repo` | Raíz, Docker, `scripts/` y skills |

- Resumen de hasta 100 caracteres, sin punto final.
- Verbo en presente, tercera persona: «agrega», «corrige», «quita».
- Un commit, un cambio. El código y su documentación van juntos.
- Sin `Co-Authored-By` ni atribución de IA.
- Solo se commitea cuando se pide. El push, solo si se pide.
- Nunca `--no-verify` ni `push --force`.

Ejemplo: `feat(backend): indexa markdown con corte por encabezados y upsert por hash`.
